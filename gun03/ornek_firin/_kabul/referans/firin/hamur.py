"""Hamur ve un listesi: python3 -m firin.hamur --sube CARSI --tarih 2026-12-10 --cikti hamur.csv"""
import sys

from .depo import Depo
from .ortak import Katalog, norm, tavan
from .uretim import ortak_arglar, uretim_satirlari, yaz_csv


def hamur_satirlari(kat, depo, sube, gun_iso):
    gram = {}
    for s in uretim_satirlari(kat, depo, sube, gun_iso):
        # KARAR: reçetesi ya da hamur türü tanımı olmayan ürün hamur listesine girmez.
        r = kat.receteler.get(s["kod"])
        if r is None or r[0] not in kat.hamurlar:
            continue
        gram[r[0]] = gram.get(r[0], 0) + s["uretim_adedi"] * r[1]
    satirlar = []
    for h in sorted(gram):
        if gram[h] == 0:
            continue
        ad, binde = kat.hamurlar[h]
        satirlar.append([h, ad, gram[h], tavan(gram[h] * binde, 1000)])
    return satirlar


def main():
    a, gun = ortak_arglar("Hamur ve un listesi")
    kat = Katalog()
    sube = norm(a.sube)
    if sube not in kat.subeler:
        print("bilinmeyen şube: %s" % a.sube, file=sys.stderr)
        return 2
    satirlar = hamur_satirlari(kat, Depo(), sube, gun.isoformat())
    satirlar.append(["TOPLAM", "Toplam", sum(s[2] for s in satirlar), sum(s[3] for s in satirlar)])
    yaz_csv(a.cikti, ["hamur", "ad", "hamur_gram", "un_gram"], satirlar)
    return 0


if __name__ == "__main__":
    sys.exit(main())
