"""Sabah üretim listesi: python3 -m firin.uretim --sube CARSI --tarih 2026-12-10 --cikti uretim.csv"""
import argparse
import csv
import os
import sys

from .depo import Depo
from .ortak import Katalog, norm, tarih_coz, tavan


def uretim_satirlari(kat, depo, sube, gun_iso):
    siparis = {}
    for s in depo.siparisler:
        if s["durum"] == "aktif" and s["sube"] == sube and s["teslim"] == gun_iso:
            for k in s["kalemler"]:
                siparis[k["kod"]] = siparis.get(k["kod"], 0) + k["adet"]
    giden, gelen, dokunan = {}, {}, set()
    for a in depo.aktarmalar:
        if a["tarih"] != gun_iso:
            continue
        if a["kaynak"] == sube:
            giden[a["kod"]] = giden.get(a["kod"], 0) + a["adet"]
            dokunan.add(a["kod"])
        if a["hedef"] == sube:
            gelen[a["kod"]] = gelen.get(a["kod"], 0) + a["adet"]
            dokunan.add(a["kod"])
    satirlar = []
    for kod in sorted(set(siparis) | dokunan):
        u = kat.urunler[kod]
        sa = siparis.get(kod, 0)
        aa = giden.get(kod, 0) - gelen.get(kod, 0)
        tepsi = tavan(max(0, sa + aa), u["tepsi"])
        satirlar.append({
            "kod": kod, "ad": u["ad"], "siparis_adedi": sa, "aktarma_adedi": aa,
            "uretim_adedi": tepsi * u["tepsi"], "tepsi": tepsi,
        })
    return satirlar


def ortak_arglar(aciklama):
    p = argparse.ArgumentParser(description=aciklama)
    p.add_argument("--sube", required=True)
    p.add_argument("--tarih", required=True)
    p.add_argument("--cikti", required=True)
    a = p.parse_args()
    gun = tarih_coz(a.tarih)
    if gun is None:
        p.error("tarih YYYY-MM-DD olmalı")
    return a, gun


def yaz_csv(yol, baslik, satirlar):
    ust = os.path.dirname(os.path.abspath(yol))
    os.makedirs(ust, exist_ok=True)
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(baslik)
        w.writerows(satirlar)


def main():
    a, gun = ortak_arglar("Sabah üretim listesi")
    kat = Katalog()
    sube = norm(a.sube)
    if sube not in kat.subeler:
        print("bilinmeyen şube: %s" % a.sube, file=sys.stderr)
        return 2
    baslik = ["kod", "ad", "siparis_adedi", "aktarma_adedi", "uretim_adedi", "tepsi"]
    satirlar = uretim_satirlari(kat, Depo(), sube, gun.isoformat())
    yaz_csv(a.cikti, baslik, [[s[k] for k in baslik] for s in satirlar])
    return 0


if __name__ == "__main__":
    sys.exit(main())
