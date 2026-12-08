"""Bir koşunun süresi, token'ı ve dolar karşılığı (ana oturum + alt ajanlar). Yalnız yerelde okur, hiçbir yere göndermez.

    python3 araclar/olc_kosu.py ~/deney/firin-D3

Claude Code oturum kayıtlarını <ayar dizini>/projects/<klasör yolu, harf ve rakam dışı karakterler '-'>/ altından okur.
Ayar dizini CLAUDE_CONFIG_DIR ortam değişkeni, yoksa ~/.claude. Aynı klasörde birden çok oturum açtıysan hepsi toplanır:
her koşu için yeni ve boş bir klasör kullan.

Süre: kayıtlardaki ilk ve son zaman damgası arası. Kullanıcı mesajı beklenen boşluklar da içindedir.
Dolar: API liste fiyatı karşılığı, abonelik ücreti değil. FIYAT tablosu videodaki hesapta kullanılan değerlerdir;
güncel fiyatı kendin kontrol et. Tabloda olmayan model "fiyatsız" diye ayrıca yazılır, sıfır sayılmaz.
Önbelleğe yazma iki katmanlıdır: 5 dakikalık yazma girişin 1,25 katı, 1 saatlik yazma 2 katı. Claude Code ana oturumda
1 saatlik, alt ajanlar 5 dakikalık katmana yazar (videodaki koşularda). Katman usage.cache_creation içinden okunur; katmanı yazmayan ya da toplamı tutmayan
istek "bilinmeyen" sayılır ve toplam dolar "—" olur. usage alanı olmayan istek de öyle. "<synthetic>" model satırları
(Claude Code'un kendi ürettiği, faturalanmayan iletiler) atlanır.

Klasör dışı yollar: araç girdilerinde geçen ev dizini altındaki mutlak yollar aranır. "~/..." ya da göreli yolla yazılan,
komut içinde birleştirilen veya bir betiğin kendi içinde açtığı yollar yakalanmaz. "yok" sonucu kanıt değil, ipucudur.
"""
import collections
import datetime
import glob
import json
import os
import re
import sys

# $/1M token: giriş, önbellekten okuma, çıkış. Önbelleğe yazma girişin katı olarak, katmana göre.
FIYAT = {
    "claude-opus-5-5": (4.00, 0.20, 20.00),
    "claude-sonnet-5-5": (2.00, 0.10, 10.00),
}
YAZMA_5DK, YAZMA_1SA = 1.25, 2.0


def kayit_dizini(calisma):
    ayar = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return os.path.join(ayar, "projects", re.sub(r"[^A-Za-z0-9]", "-", calisma))


def olc(calisma):
    calisma = os.path.abspath(os.path.expanduser(calisma))
    dizin = kayit_dizini(calisma)
    gercek = os.path.realpath(calisma)
    dosyalar = sorted(glob.glob(os.path.join(dizin, "**", "*.jsonl"), recursive=True))
    if not dosyalar:
        sys.exit("kayıt bulunamadı: " + dizin)
    kalemler, araclar, alt_ajan, disari, zamanlar = {}, collections.Counter(), collections.Counter(), set(), []
    ev = os.path.expanduser("~")
    for yol in dosyalar:
        kaynak = "alt" if os.sep + "subagents" + os.sep in yol else "ana"
        for satir in open(yol, encoding="utf-8"):
            try:
                d = json.loads(satir)
            except ValueError:
                continue
            if d.get("timestamp"):
                zamanlar.append(datetime.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")))
            m = d.get("message") or {}
            if d.get("type") != "assistant":
                continue
            if m.get("model") == "<synthetic>":
                continue
            if m.get("id"):
                kalemler[m["id"]] = (m.get("model"), m.get("usage"), kaynak)
            else:
                kalemler[("kimliksiz", len(kalemler))] = (m.get("model"), None, kaynak)
            for c in m.get("content") or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    araclar[(kaynak, c["name"])] += 1
                    if c["name"] in ("Agent", "Task"):
                        alt_ajan[c["input"].get("subagent_type", "?")] += 1
                    for p in re.findall(r"(%s/[^\s\"'\\]+)" % re.escape(ev), json.dumps(c["input"], ensure_ascii=False)):
                        p = p.rstrip(".,;:)]}`")
                        if not any(p == k or p.startswith(k + os.sep) for k in (calisma, gercek)):
                            disari.add(p.replace(ev, "~", 1))
    alanlar = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")
    toplam, dolar = collections.defaultdict(collections.Counter), collections.Counter()
    fiyatsiz, bilinmeyen = collections.Counter(), collections.Counter()
    for model, u, kaynak in kalemler.values():
        t = toplam[(kaynak, model)]
        t["istek"] += 1
        if not isinstance(u, dict) or any(not isinstance(u.get(k), int) for k in alanlar):
            bilinmeyen[(kaynak, model)] += 1
            continue
        for k in alanlar:
            t[k] += u[k]
        cc = u.get("cache_creation") or {}
        w5, w1 = cc.get("ephemeral_5m_input_tokens"), cc.get("ephemeral_1h_input_tokens")
        if not (isinstance(w5, int) and isinstance(w1, int) and w5 + w1 == u["cache_creation_input_tokens"]):
            bilinmeyen[(kaynak, model)] += 1
            continue
        t["yazma_5dk"] += w5
        t["yazma_1sa"] += w1
        f = FIYAT.get(model)
        if f is None:
            fiyatsiz[str(model)] += 1
            continue
        dolar[(kaynak, model)] += (u["input_tokens"] * f[0] + u["cache_read_input_tokens"] * f[1] + u["output_tokens"] * f[2]
                                   + (w5 * YAZMA_5DK + w1 * YAZMA_1SA) * f[0]) / 1e6
    return dict(dosya=len(dosyalar), sure=(max(zamanlar) - min(zamanlar)).total_seconds() if zamanlar else None,
                toplam=toplam, dolar=dolar, fiyatsiz=fiyatsiz, bilinmeyen=bilinmeyen,
                araclar=araclar, alt_ajan=alt_ajan, disari=disari)


def yazdir(d):
    s = d["sure"]
    print("kayıt dosyası:", d["dosya"])
    print("süre:", "—" if s is None else f"{int(s) // 60} dk {int(s) % 60} sn (ilk ve son kayıt arası)")
    for (kaynak, model), t in sorted(d["toplam"].items(), key=lambda x: str(x[0])):
        if d["bilinmeyen"][(kaynak, model)]:
            para = f"— ({d['bilinmeyen'][(kaynak, model)]} istekte usage ya da yazma katmanı okunamadı)"
        elif (kaynak, model) in d["dolar"]:
            para = f"${d['dolar'][(kaynak, model)]:.2f}"
        else:
            para = "fiyatsız"
        print(f"{kaynak:4} {model}: {t['istek']} istek, giriş {t['input_tokens']}, önbellekten okuma {t['cache_read_input_tokens']}, "
              f"önbelleğe yazma {t['cache_creation_input_tokens']} (5 dk {t['yazma_5dk']}, 1 saat {t['yazma_1sa']}), "
              f"çıkış {t['output_tokens']}, {para}")
    if d["bilinmeyen"]:
        print("TOPLAM dolar: — (hesaplanamayan istek: %d)" % sum(d["bilinmeyen"].values()))
    elif d["fiyatsiz"]:
        print("TOPLAM dolar: — (fiyatı bilinmeyen model var: %s)" % dict(d["fiyatsiz"]))
    else:
        print("TOPLAM dolar: %.2f (API karşılığı)" % sum(d["dolar"].values()))
    print("araç çağrıları:", {f"{k[0]}:{k[1]}": v for k, v in sorted(d["araclar"].items())})
    print("alt ajan çağrıları:", dict(d["alt_ajan"]) or "yok")
    print("çalışma klasörü dışındaki yollar:", sorted(d["disari"]) or "yok")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    yazdir(olc(sys.argv[1]))
