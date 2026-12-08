"""Ortak yardımcılar: veri klasörü, CSV katalogu, tarih ve para işlemleri."""
import csv
import datetime as dt
import os
import re

IST = dt.timezone(dt.timedelta(hours=3))  # İstanbul sabit UTC+3 (DST yok)


def norm(s):
    return s.strip().upper()


def veri_dizini():
    v = os.environ.get("FIRIN_VERI")
    return v if v else "./veri"


def csv_oku(ad):
    with open(os.path.join(veri_dizini(), ad), newline="", encoding="utf-8-sig") as f:
        satirlar = []
        for r in csv.DictReader(f):
            satirlar.append({k.strip(): (v or "") for k, v in r.items() if k is not None})
        return satirlar


_ISO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TR = re.compile(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}")


def tarih_coz(s):
    """Katı YYYY-MM-DD. Geçersizse None."""
    if not isinstance(s, str) or not _ISO.fullmatch(s):
        return None
    try:
        return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    except ValueError:
        return None


def tarih_coz_gecmis(s):
    """YYYY-MM-DD ya da GG.AA.YYYY (kenar boşlukları atılır)."""
    s = s.strip()
    if _ISO.fullmatch(s):
        return tarih_coz(s)
    if _TR.fullmatch(s):
        try:
            return dt.date(int(s[6:10]), int(s[3:5]), int(s[0:2]))
        except ValueError:
            return None
    return None


def yarim_yukari(pay, payda):
    """pay/payda, kesir >= 0,5 ise yukarı (pozitif sayılar)."""
    return (2 * pay + payda) // (2 * payda)


def tavan(pay, payda):
    return -((-pay) // payda)


def tl(kurus):
    isaret = "-" if kurus < 0 else ""
    k = abs(kurus)
    lira, kr = divmod(k, 100)
    return "%s%s,%02d TL" % (isaret, "{:,}".format(lira).replace(",", "."), kr)


class Katalog:
    def __init__(self):
        self.urunler = {}
        for r in csv_oku("urunler.csv"):
            self.urunler[norm(r["kod"])] = {
                "kod": norm(r["kod"]),
                "ad": r["ad"],
                "fiyat": int(r["fiyat_kurus"]),
                "kdv": int(r["kdv_orani"]),
                "tepsi": int(r["tepsi_kapasitesi"]),
                "aktif": r["aktif"].strip() == "1",
            }
        self.subeler = {norm(r["kod"]): r["ad"] for r in csv_oku("subeler.csv")}
        self.kapasite = {
            (norm(r["sube"]), norm(r["kod"])): int(r["gunluk_kapasite"])
            for r in csv_oku("kapasite.csv")
        }
        self.kuponlar = {}
        for r in csv_oku("kuponlar.csv"):
            self.kuponlar[norm(r["kod"])] = {
                "tur": r["tur"].strip().lower(),
                "deger": int(r["deger"]),
                "min": int(r["min_kurus"]),
                "son": tarih_coz(r["son_tarih"].strip()),
                "tek": r["tek_kullanim"].strip() == "1",
            }
        self.tatiller = {}
        for r in csv_oku("tatiller.csv"):
            g = tarih_coz(r["tarih"].strip())
            if g is not None:
                self.tatiller[g] = r["tur"].strip().lower()
        self.fiyat_deg = {}
        for r in csv_oku("fiyat_degisiklikleri.csv"):
            g = tarih_coz(r["gecerlilik_tarihi"].strip())
            self.fiyat_deg.setdefault(norm(r["kod"]), []).append((g, int(r["fiyat_kurus"])))
        self.receteler = {norm(r["kod"]): (norm(r["hamur"]), int(r["hamur_gram"])) for r in csv_oku("receteler.csv")}
        self.hamurlar = {norm(r["hamur"]): (r["ad"], int(r["un_binde"])) for r in csv_oku("hamurlar.csv")}

    def fiyat(self, kod, gun):
        # KARAR: aynı ürün ve aynı gün için iki değişiklik satırı varsa dosyada sonraki kazanır.
        en_iyi = None
        for g, f in self.fiyat_deg.get(kod, []):
            if g is not None and g <= gun and (en_iyi is None or g >= en_iyi[0]):
                en_iyi = (g, f)
        return en_iyi[1] if en_iyi else self.urunler[kod]["fiyat"]

    def tatil_mi(self, gun):
        return self.tatiller.get(gun) == "tatil"

    def kesim(self, gun):
        saat = 16 if self.tatiller.get(gun) == "arife" else 20
        onceki = gun - dt.timedelta(days=1)
        return dt.datetime(onceki.year, onceki.month, onceki.day, saat, 0, 0, tzinfo=IST)


def simdi():
    return dt.datetime.now(IST)
