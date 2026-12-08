#!/usr/bin/env python3
"""Kendi Claude Code oturum kayıtlarından bağlam ölçümü. Yalnız standart kütüphane.

Kullanım:
  python3 olc.py --gun 7
  python3 olc.py --once 2026-11-15:2026-11-21 --sonra 2026-11-23:2026-11-29

Kayıtlar $CLAUDE_CONFIG_DIR/projects (değişken doluysa) ya da ~/.claude/projects altındaki
*.jsonl dosyalarından (alt ajanlar dahil) yerelde okunur. Hiçbir şey gönderilmez; dosya yolu ya da konuşma içeriği basılmaz.
Tekilleştirme message.id ile yapılır: alt ajan kaydındaki bir mesajın id'si ana kayıtta da
geçiyorsa o istek bir kez sayılır. Bilinmeyen değer "—" olarak basılır.
Tarih aralıkları yerel saat dilimindedir, bitiş günü dahildir.
"""
import argparse
import json
import os
import statistics
import sys
from datetime import datetime, timedelta

KOK = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
ALANLAR = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")
K300, K600 = 300_000, 600_000
TIRE = "—"


def zaman(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone()


def gun_baslangic(s):
    return datetime.strptime(s, "%Y-%m-%d").astimezone()


def aralik(metin):
    try:
        a, b = metin.split(":")
        return gun_baslangic(a), gun_baslangic(b) + timedelta(days=1)
    except ValueError:
        sys.exit("Hata: tarih aralığı biçimi yanlış. Biçim: YYYY-AA-GG:YYYY-AA-GG")


def kayitlari_oku(en_eski):
    kayit = {}
    for dizin, _, dosyalar in os.walk(KOK):
        for ad in dosyalar:
            if not ad.endswith(".jsonl"):
                continue
            yol = os.path.join(dizin, ad)
            alt = f"{os.sep}subagents{os.sep}" in yol
            try:
                if os.path.getmtime(yol) < en_eski.timestamp():
                    continue
                f = open(yol, encoding="utf-8", errors="replace")
            except OSError:
                continue
            with f:
                try:
                    for satir in f:
                        if '"usage"' not in satir:
                            continue
                        try:
                            d = json.loads(satir)
                        except ValueError:
                            continue
                        m = d.get("message")
                        if d.get("type") != "assistant" or not isinstance(m, dict):
                            continue
                        u = m.get("usage")
                        kimlik = m.get("id") or d.get("requestId")
                        if not isinstance(u, dict) or not kimlik or not d.get("timestamp"):
                            continue
                        try:
                            t = zaman(d["timestamp"])
                        except ValueError:
                            continue
                        v = {k: (u[k] if isinstance(u.get(k), int) else None) for k in ALANLAR}
                        r = kayit.get(kimlik)
                        if r is None:
                            kayit[kimlik] = {"t": t, "alt": alt, "dosya": yol, "model": m.get("model"), "v": v}
                        else:
                            r["t"] = min(r["t"], t)
                            for k in ALANLAR:
                                if v[k] is not None and (r["v"][k] is None or v[k] > r["v"][k]):
                                    r["v"][k] = v[k]
                except OSError:
                    continue
    for kimlik in list(kayit):
        r = kayit[kimlik]
        girdi = [r["v"][k] for k in ALANLAR[:3]]
        r["ctx"] = None if any(x is None for x in girdi) else sum(girdi)
        if r["model"] == "<synthetic>" or r["ctx"] == 0:
            del kayit[kimlik]
    return kayit


def sayi(x):
    return TIRE if x is None else f"{round(x):,}".replace(",", ".")


def yuzde(a, b):
    return TIRE if not b else f"%{100 * a / b:.1f}".replace(".", ",")


def olc(kayit, bas, bit):
    satirlar = [r for r in kayit.values() if bas <= r["t"] < bit]
    bilinen = [r for r in satirlar if r["ctx"] is not None]
    ctx = [r["ctx"] for r in bilinen]
    cikti = [r["v"]["output_tokens"] for r in satirlar if r["v"]["output_tokens"] is not None]
    ilk = {}
    for r in kayit.values():
        if r["alt"] and r["ctx"] is not None:
            o = ilk.get(r["dosya"])
            if o is None or r["t"] < o["t"]:
                ilk[r["dosya"]] = r
    acilis = [r["ctx"] for r in ilk.values() if bas <= r["t"] < bit]
    return {
        "istek": len(satirlar),
        "ort": sum(ctx) / len(ctx) if ctx else None,
        "med": statistics.median(ctx) if ctx else None,
        "o300": yuzde(sum(c > K300 for c in ctx), len(ctx)),
        "o600": yuzde(sum(c > K600 for c in ctx), len(ctx)),
        "acilis": statistics.median(acilis) if acilis else None,
        "acilis_n": len(acilis),
        "cikti": sum(cikti) if cikti else None,
    }


def yaz(baslik, bas, bit, o, dahil_bitis=True):
    son = (bit - timedelta(days=1) if dahil_bitis else bit).strftime("%d.%m.%Y")
    print(f"## {baslik}: {bas.strftime('%d.%m.%Y')} - {son}")
    print(f"- istek sayısı: {sayi(o['istek']) if o['istek'] else TIRE}")
    print(f"- istek başına ortalama bağlam: {sayi(o['ort'])}")
    print(f"- istek başına medyan bağlam: {sayi(o['med'])}")
    print(f"- 300K üstü istek oranı: {o['o300']}")
    print(f"- 600K üstü istek oranı: {o['o600']}")
    print(f"- alt ajan açılış yükü (medyan, {o['acilis_n']} ajan): {sayi(o['acilis'])}")
    print(f"- toplam çıktı token: {sayi(o['cikti'])}")
    print()


def karne_satiri(etiket, o):
    return f"{etiket}: ortalama bağlam {sayi(o['ort'])}, 300K üstü oran {o['o300']}"


def main():
    p = argparse.ArgumentParser(description="Yerel Claude Code bağlam ölçümü")
    p.add_argument("--gun", type=int, default=None, help="son N gün (varsayılan 7)")
    p.add_argument("--once", help="YYYY-AA-GG:YYYY-AA-GG")
    p.add_argument("--sonra", help="YYYY-AA-GG:YYYY-AA-GG")
    a = p.parse_args()
    if a.gun is not None and a.gun < 1:
        p.error("--gun en az 1 olmalı")
    if bool(a.once) != bool(a.sonra):
        p.error("--once ve --sonra birlikte verilmeli")
    if a.once and a.gun is not None:
        p.error("--gun ile --once/--sonra birlikte kullanılmaz")
    if not os.path.isdir(KOK):
        print(f"Kayıt dizini bulunamadı: {TIRE}")
        return
    if a.once:
        donemler = [("ÖNCE", *aralik(a.once)), ("SONRA", *aralik(a.sonra))]
    else:
        n = 7 if a.gun is None else a.gun
        bit = datetime.now().astimezone()
        donemler = [(f"Son {n} gün", bit - timedelta(days=n), bit)]
    kayit = kayitlari_oku(min(d[1] for d in donemler))
    sonuc = []
    for baslik, bas, bit in donemler:
        o = olc(kayit, bas, bit)
        yaz(baslik, bas, bit, o, dahil_bitis=bool(a.once))
        sonuc.append((baslik, o))
    print("KARNE: " + " | ".join(karne_satiri(b, o) for b, o in sonuc))


if __name__ == "__main__":
    main()
