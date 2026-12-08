"""Tohumlanmış hata sınaması: referansın bir kopyasına tek hata ekler, gizli testi koşar.
python3 -I _kabul/mutasyon.py  (ornek_firin klasöründen)
"""
import os
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.abspath(__file__))
GOREV = os.path.join(KOK, "..", "gorev")
REF = os.path.join(KOK, "referans", "firin")

M = {
    "abonelik indirimi yukarı yuvarlanır": ("siparis.py", "indirim = urun * 5 // 100", "indirim = -(-urun * 5 // 100)"),
    "tatil haftası atlanmaz": ("siparis.py", "aktif = [d for d in gunler if not kat.tatil_mi(d)]", "aktif = list(gunler)"),
    "abonelik kapasitesi yalnız ilk gün": ("siparis.py", "    for d in aktif:\n        kapasite_denetle(", "    for d in aktif[:1]:\n        kapasite_denetle("),
    "abonelik iptali kesime bakmaz": ("siparis.py", ' and zaman < kat.kesim(tarih_coz(s["teslim"]))', ""),
    "değiştirmede abonelik indirimi düşer": ("siparis.py", "_hesapla(kat, depo, g, kalemler, abonelik, s[\"no\"])", "_hesapla(kat, depo, g, kalemler, False, s[\"no\"])"),
    "aktarma hedefi artırmaz": ("siparis.py", 'c += a["adet"]', "c += 0"),
    "aktarmada kaynak denetimi yok": ("siparis.py", '- g["adet"] < siparis_toplami', "< siparis_toplami"),
    "üretimde aktarma yönü ters": ("uretim.py", "aa = giden.get(kod, 0) - gelen.get(kod, 0)", "aa = gelen.get(kod, 0) - giden.get(kod, 0)"),
    "üretimde sıfıra kırpma yok": ("uretim.py", "max(0, sa + aa)", "abs(sa + aa)"),
    "hamur sipariş adedinden": ("hamur.py", 's["uretim_adedi"] * r[1]', 's["siparis_adedi"] * r[1]'),
    "un aşağı yuvarlanır": ("hamur.py", "tavan(gram[h] * binde, 1000)", "gram[h] * binde // 1000"),
    "raporda abonelik sayısı yok": ("rapor.py", 'sum(1 for s in gecerli if s["abonelik"])', "0"),
}

for ad, (dosya, eski, yeni) in M.items():
    d = tempfile.mkdtemp()
    try:
        shutil.copytree(GOREV, d, dirs_exist_ok=True)
        shutil.copytree(REF, os.path.join(d, "firin"))
        yol = os.path.join(d, "firin", dosya)
        metin = open(yol, encoding="utf-8").read()
        if metin.count(eski) != 1:
            print(f"{ad}: DESEN {metin.count(eski)} kez bulundu, atlandı", flush=True)
            continue
        open(yol, "w", encoding="utf-8").write(metin.replace(eski, yeni))
        r = subprocess.run([sys.executable, "-I", os.path.join(KOK, "kabul.py"), d],
                           capture_output=True, text=True, timeout=900)
        kalan = [s for s in r.stdout.splitlines() if s.startswith("KALDI")]
        son = [s for s in r.stdout.splitlines() if s.startswith("KABUL")]
        print(f"{ad}: {son[-1] if son else 'rc=%d' % r.returncode}", flush=True)
        for s in kalan:
            print("   ", s[:110], flush=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)
