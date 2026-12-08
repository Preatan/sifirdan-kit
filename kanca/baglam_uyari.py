#!/usr/bin/env python3
"""Bağlam uyarı kancası (Claude Code PostToolUse). Yalnız standart kütüphane.

Stdin'deki JSON'dan transcript_path okunur, son assistant mesajının usage alanından
bağlam hesaplanır: input_tokens + cache_read_input_tokens + cache_creation_input_tokens.
Eşik (BAGLAM_ESIK, varsayılan 300000) aşılınca kullanıcıya ve modele kısa uyarı verilir.
Aynı uyarı her araç çağrısında tekrarlanmasın diye her 50K'lık yeni bantta bir kez çıkar.
Hiçbir şeyi durdurmaz. Hata olursa sessizce çıkar.
"""
import json
import os
import sys
import tempfile

try:
    ESIK = int(os.environ.get("BAGLAM_ESIK", "300000"))
except ValueError:
    ESIK = 300000
BANT = 50000
ALANLAR = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


def son_baglam(yol):
    boyut = os.path.getsize(yol)
    with open(yol, "rb") as f:
        f.seek(max(0, boyut - 2_000_000))
        satirlar = f.read().splitlines()
    for satir in reversed(satirlar):
        if b'"compact_boundary"' in satir:
            return None
        if b'"usage"' not in satir:
            continue
        try:
            o = json.loads(satir)
        except ValueError:
            continue
        m = o.get("message")
        if o.get("type") != "assistant" or not isinstance(m, dict):
            continue
        u = m.get("usage") or {}
        toplam = sum(u.get(k) or 0 for k in ALANLAR)
        if toplam > 0:
            return toplam
    return None


def main():
    girdi = json.load(sys.stdin)
    if girdi.get("agent_id"):
        return
    yol = girdi.get("transcript_path") or ""
    if not yol or not os.path.exists(yol):
        return
    baglam = son_baglam(yol)
    oturum = "".join(c for c in str(girdi.get("session_id") or "") if c.isalnum() or c == "-")
    if not oturum:
        return
    durum = os.path.join(tempfile.gettempdir(), f"baglam_uyari_{oturum}.txt")
    if baglam is None or baglam < ESIK:
        if os.path.exists(durum):
            os.remove(durum)
        return
    bant = (baglam - ESIK) // BANT
    try:
        with open(durum) as f:
            onceki = int(f.read())
    except (OSError, ValueError):
        onceki = -1
    if bant <= onceki:
        return
    with open(durum, "w") as f:
        f.write(str(bant))
    k = round(baglam / 1000)
    kisa = f"Bağlam {k}K, eşik {ESIK // 1000}K aşıldı. İşi bitir, devir notu yaz, yeni oturum aç."
    print(json.dumps({
        "systemMessage": kisa,
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": kisa + " Her mesaj bütün bağlamı baştan okuyor; "
            "elindeki adımı bitir, devir_notu.md dosyasını doldur ve kullanıcıdan yeni oturum açmasını iste.",
        },
    }, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # kanca oturumu bozmamalı
    sys.exit(0)
