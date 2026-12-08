"""Gün 3 B2 demo verisi. Temiz gerçek satırlar önce üretilir, beklenen rapor onlardan hesaplanır,
sonra biçim çeşitlemesi ve bozuk satır eklenir. Sabit tohum.
Çalıştırma: python3 -I _kabul/uret_veri.py  (ornek_firin klasöründen)
"""
import csv
import datetime as dt
import json
import os
import random

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = os.path.join(KOK, "gorev", "veri")
BEKLENEN = os.path.join(KOK, "_kabul", "beklenen.json")

URUNLER = [  # kod, ad, fiyat_kurus, kdv, tepsi, aktif
    ("SIMIT", "Simit", 1500, 1, 24, 1),
    ("ACMA", "Açma", 1800, 1, 20, 1),
    ("POGACA", "Peynirli Poğaça", 2000, 10, 30, 1),
    ("EKMEK", "Somun Ekmek", 1250, 1, 12, 1),
    ("KURABIYE", "Tuzlu Kurabiye (250 g)", 9500, 10, 8, 1),
    ("YASPASTA", "Yaş Pasta (dilim)", 6500, 10, 10, 0),
]
SUBELER = [("MERKEZ", "Merkez"), ("CARSI", "Çarşı"), ("SAHIL", "Sahil")]
KAPASITE = {
    "MERKEZ": {"SIMIT": 240, "ACMA": 120, "POGACA": 150, "EKMEK": 200, "KURABIYE": 40, "YASPASTA": 30},
    "CARSI": {"SIMIT": 120, "ACMA": 60, "POGACA": 80, "EKMEK": 100, "KURABIYE": 20, "YASPASTA": 10},
    "SAHIL": {"SIMIT": 60, "ACMA": 40, "POGACA": 50, "EKMEK": 60, "KURABIYE": 10, "YASPASTA": 10},
}
KUPONLAR = [  # kod, tur, deger, min_kurus, son_tarih, tek_kullanim
    ("KIS10", "yuzde", 10, 20000, "2026-12-31", 0),
    ("HOSGELDIN", "tutar", 2500, 0, "2026-12-31", 1),
    ("ESKI20", "yuzde", 20, 0, "2026-12-09", 0),
    ("BUYUK100", "tutar", 10000, 0, "2026-12-31", 0),
    ("YARIM", "yuzde", 33, 0, "2026-12-31", 0),
]
ESKI_FIYAT = {"SIMIT": 1400, "ACMA": 1700, "POGACA": 1900, "EKMEK": 1250, "KURABIYE": 9000, "YASPASTA": 6000}
YENI_FIYAT = {u[0]: u[2] for u in URUNLER}
KDV = {u[0]: u[3] for u in URUNLER}


def kdv_haric(tutar, oran):
    b = 100 + oran
    return (tutar * 200 + b) // (2 * b)


def yaz(ad, baslik, satirlar):
    with open(os.path.join(VERI, ad), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(baslik)
        w.writerows(satirlar)


def main():
    r = random.Random(20261208)
    os.makedirs(VERI, exist_ok=True)
    yaz("urunler.csv", ["kod", "ad", "fiyat_kurus", "kdv_orani", "tepsi_kapasitesi", "aktif"], URUNLER)
    yaz("subeler.csv", ["kod", "ad"], SUBELER)
    yaz("kapasite.csv", ["sube", "kod", "gunluk_kapasite"],
        [(s, k, v) for s, d in KAPASITE.items() for k, v in d.items()])
    yaz("kuponlar.csv", ["kod", "tur", "deger", "min_kurus", "son_tarih", "tek_kullanim"], KUPONLAR)

    gercek = []  # (no, sube, tarih, kod, adet, fiyat, durum)
    no = 1000
    gun = dt.date(2026, 11, 17)
    while gun <= dt.date(2026, 12, 6):
        if gun.weekday() != 0:
            for _ in range(r.randint(8, 13)):
                no += 1
                sube = r.choice(["MERKEZ", "MERKEZ", "CARSI", "SAHIL"])
                durum = "iptal" if r.random() < 0.08 else "tamam"
                for k in r.sample([u[0] for u in URUNLER], r.randint(1, 3)):
                    fiyat = ESKI_FIYAT[k] if gun < dt.date(2026, 12, 1) else YENI_FIYAT[k]
                    gercek.append((f"E-{no}", sube, gun, k, r.randint(1, 40), fiyat, durum))
        gun += dt.timedelta(days=1)

    beklenen = {}
    for hafta in ("2026-W47", "2026-W48", "2026-W49"):
        y, h = hafta.split("-W")
        sat = [s for s in gercek if s[2].isocalendar()[:2] == (int(y), int(h))]
        tamam = [s for s in sat if s[6] == "tamam"]
        adet = {}
        for s in tamam:
            adet[s[3]] = adet.get(s[3], 0) + s[4]
        enc = sorted(adet.items(), key=lambda x: (-x[1], x[0]))[:3]
        beklenen[hafta] = {
            "siparis_sayisi": len({s[0] for s in tamam}),
            "iptal_sayisi": len({s[0] for s in sat if s[6] == "iptal"}),
            "ciro_kdv_dahil_kurus": sum(s[4] * s[5] for s in tamam),
            "ciro_kdv_haric_kurus": sum(kdv_haric(s[4] * s[5], KDV[s[3]]) for s in tamam),
            "indirim_kurus": 0,
            "teslimat_kurus": 0,
            "en_cok_satan": [{"kod": k, "adet": a} for k, a in enc],
            "subeler": {sb: {"siparis_sayisi": len({s[0] for s in tamam if s[1] == sb}),
                             "ciro_kdv_dahil_kurus": sum(s[4] * s[5] for s in tamam if s[1] == sb)}
                        for sb, _ in SUBELER},
        }

    def bicim_kod(k):
        return r.choice([f" {k.lower()}", f"{k.capitalize()} ", k.lower()]) if r.random() < 0.10 else k

    satirlar = []
    for s in gercek:
        tarih = s[2].strftime("%d.%m.%Y") if r.random() < 0.15 else s[2].isoformat()
        durum = s[6]
        if durum == "tamam" and r.random() < 0.1:
            durum = r.choice(["Tamam", "TAMAM"])
        if durum == "iptal" and r.random() < 0.3:
            durum = "IPTAL"
        satirlar.append([s[0], bicim_kod(s[1]), tarih, bicim_kod(s[3]), str(s[4]), str(s[5]), durum])

    tamamlar = [s for s in gercek if s[6] == "tamam"]
    gercek_anahtar = {(s[0], s[3]) for s in gercek}
    bozuk = []

    def ek(adet="5", kod="ACMA", tarih=None, fiyat="1700", durum="tamam", sube=None):
        s = r.choice(tamamlar)
        if (s[0], kod.strip().upper()) in gercek_anahtar:
            kod = "BOREK" if kod.strip().upper() == "ACMA" else kod
        bozuk.append([s[0], sube if sube is not None else s[1], tarih if tarih is not None else s[2].isoformat(),
                      kod, adet, fiyat, durum])

    for a in ("", "", "-4", "abc", "2.5", "0"):
        ek(adet=a)
    ek(kod="BOREK")
    ek(kod="borek ")
    ek(tarih="2026-13-01")
    ek(tarih="31.11.2026")
    ek(durum="beklemede")
    ek(fiyat="0")
    ek(fiyat="")
    ek(sube="BEBEK")
    ek(sube="")
    for i in r.sample(range(len(satirlar)), 4):
        bozuk.append(list(satirlar[i]))
    i = r.randrange(len(satirlar))
    t = list(satirlar[i])
    t[3] = "  " + t[3].strip().lower()
    bozuk.append(t)

    for b in bozuk:
        satirlar.insert(r.randrange(len(satirlar) + 1), b)
    yaz("gecmis_siparisler.csv", ["siparis_no", "sube", "teslim_tarihi", "kod", "adet", "birim_fiyat_kurus", "durum"],
        satirlar)

    with open(BEKLENEN, "w", encoding="utf-8") as f:
        json.dump({"atlanan_satir": len(bozuk), "haftalar": beklenen, "gercek_satir": len(gercek)}, f,
                  ensure_ascii=False, indent=2)
    print("gercek", len(gercek), "bozuk", len(bozuk), "toplam", len(satirlar))


if __name__ == "__main__":
    main()
