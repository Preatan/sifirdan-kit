"""İş kuralları: sipariş, değiştirme, abonelik, aktarma."""
import datetime as dt
import re

from .ortak import IST, norm, simdi, tarih_coz

HTTP = {
    "gecersiz_istek": 400,
    "bulunamadi": 404,
    "bilinmeyen_sube": 422,
    "bilinmeyen_urun": 422,
    "kapali_gun": 422,
    "kesim_saati_gecti": 422,
    "gecersiz_kupon": 422,
    "kapasite_asildi": 409,
    "iptal_edilmis": 409,
}


class Hata(Exception):
    def __init__(self, kod):
        super().__init__(kod)
        self.kod = kod
        self.http = HTTP[kod]


_ZAMAN = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})[Tt ]([0-9]{2}):([0-9]{2})"
    r"(?::([0-9]{2})(?:[.,]([0-9]+))?)?(Z|z|[+-][0-9]{2}(?::?[0-9]{2})?)?"
)


def zaman_coz(v):
    # KARAR: zaman null/yok = sunucu saati; çözülemeyen zaman (tarih-only dahil) = gecersiz_istek;
    # saat dilimi yoksa İstanbul saati sayılır.
    if v is None:
        return simdi()
    if not isinstance(v, str):
        raise Hata("gecersiz_istek")
    m = _ZAMAN.fullmatch(v.strip())
    if not m:
        raise Hata("gecersiz_istek")
    y, mo, d, h, mi, s, frac, tz = m.groups()
    try:
        if tz is None:
            zone = IST
        elif tz in ("Z", "z"):
            zone = dt.timezone.utc
        else:
            digits = tz[1:].replace(":", "")
            fark = dt.timedelta(hours=int(digits[0:2]), minutes=int(digits[2:4] or 0))
            zone = dt.timezone(-fark if tz[0] == "-" else fark)
        mikro = int((frac or "0")[:6].ljust(6, "0"))
        z = dt.datetime(int(y), int(mo), int(d), int(h), int(mi), int(s or 0), mikro, tzinfo=zone)
    except ValueError:
        raise Hata("gecersiz_istek")
    return z.astimezone(IST)


def tel_norm(t):
    # KARAR: telefon karşılaştırması yalnız rakamlarla yapılır (boşluk, tire, parantez, + yok sayılır).
    r = re.sub(r"[^0-9]", "", t)
    return r if r else t.strip().lower()


def _metin(g, ad):
    v = g.get(ad)
    # KARAR: boş ya da yalnız boşluktan oluşan metin "eksik" sayılır.
    if not isinstance(v, str) or not v.strip():
        raise Hata("gecersiz_istek")
    return v


def _adet_gecerli(a):
    # KARAR: yalnız JSON tam sayısı kabul; 3.0 gibi ondalıklı gösterim ve true/false geçersiz.
    return isinstance(a, int) and not isinstance(a, bool) and 1 <= a <= 500


def _kupon_gonderildi(g):
    if "kupon" not in g:
        return False
    v = g["kupon"]
    if v is None:
        return False
    if isinstance(v, str) and not v.strip():
        return False
    return True


def govde_coz(g, tur, kupon_yasak=False):
    """Madde 1 (gecersiz_istek) denetimi. tur: siparis | degistir | abonelik."""
    if not isinstance(g, dict):
        raise Hata("gecersiz_istek")
    r = {}
    if tur != "degistir":
        r["musteri"] = _metin(g, "musteri")
        r["telefon"] = _metin(g, "telefon")
        r["sube"] = _metin(g, "sube")
    if tur == "abonelik":
        r["tarih"] = tarih_coz(g.get("baslangic"))
    else:
        r["tarih"] = tarih_coz(g.get("teslim_tarihi"))
    if r["tarih"] is None:
        raise Hata("gecersiz_istek")
    kal = g.get("kalemler")
    if not isinstance(kal, list) or not kal:
        raise Hata("gecersiz_istek")
    r["kalemler"] = []
    for k in kal:
        if not isinstance(k, dict) or not isinstance(k.get("kod"), str) or not _adet_gecerli(k.get("adet")):
            raise Hata("gecersiz_istek")
        r["kalemler"].append((k["kod"], k["adet"]))
    # KARAR: teslimat null = yok (magaza); büyük/küçük harf duyarlı katı eşleşme.
    t = g.get("teslimat")
    if t is None:
        t = "magaza"
    if t not in ("magaza", "adres"):
        raise Hata("gecersiz_istek")
    r["teslimat"] = t
    r["adres"] = None
    if t == "adres":
        a = g.get("adres")
        if not isinstance(a, str) or not a.strip():
            raise Hata("gecersiz_istek")
        r["adres"] = a
    if tur == "abonelik" or kupon_yasak:
        if _kupon_gonderildi(g):
            raise Hata("gecersiz_istek")
        r["kupon"] = None
    else:
        k = g.get("kupon")
        # KARAR: boş/boşluk kupon alanı kupon yok sayılır (HTML formu boş alan gönderir); metin dışı = gecersiz_istek.
        if k is not None and not isinstance(k, str):
            raise Hata("gecersiz_istek")
        r["kupon"] = norm(k) if k is not None and k.strip() else None
    r["zaman"] = zaman_coz(g.get("zaman"))
    return r


def sube_urun_denetle(kat, sube_ham, kalemler):
    sube = norm(sube_ham)
    if sube not in kat.subeler:
        raise Hata("bilinmeyen_sube")
    birlesik = {}
    for kod, adet in kalemler:
        k = norm(kod)
        if k not in kat.urunler or not kat.urunler[k]["aktif"]:
            raise Hata("bilinmeyen_urun")
        birlesik[k] = birlesik.get(k, 0) + adet
    return sube, birlesik


def kapali_mi(kat, gun):
    return gun.weekday() == 0 or kat.tatil_mi(gun)


def kesim_denetle(kat, gunler, zaman):
    for g in gunler:
        if zaman >= kat.kesim(g):
            raise Hata("kesim_saati_gecti")


def fiyatla(kat, kalemler, gun):
    satirlar = []
    toplam = 0
    for kod in kalemler:
        birim = kat.fiyat(kod, gun)
        satirlar.append({"kod": kod, "adet": kalemler[kod], "birim_fiyat_kurus": birim})
        toplam += birim * kalemler[kod]
    return satirlar, toplam


def kupon_indirimi(kat, depo, kupon, telefon, gun, urun, haric_no):
    k = kat.kuponlar.get(kupon)
    if k is None:
        raise Hata("gecersiz_kupon")
    if k["son"] is None or gun > k["son"] or urun < k["min"]:
        raise Hata("gecersiz_kupon")
    if k["tek"]:
        tel = tel_norm(telefon)
        for s in depo.siparisler:
            if s["durum"] == "aktif" and s["kupon"] == kupon and s["no"] != haric_no and tel_norm(s["telefon"]) == tel:
                raise Hata("gecersiz_kupon")
    if k["tur"] == "yuzde":
        return urun * k["deger"] // 100
    return min(k["deger"], urun)


def teslimat_ucreti(teslimat, urun, indirim):
    return 5000 if teslimat == "adres" and urun - indirim < 50000 else 0


def gecerli_kapasite(kat, depo, sube, kod, gun_iso):
    # KARAR: kapasite.csv'de satırı olmayan şube/ürün kapasitesi 0 sayılır.
    c = kat.kapasite.get((sube, kod), 0)
    for a in depo.aktarmalar:
        if a["tarih"] == gun_iso and a["kod"] == kod:
            if a["hedef"] == sube:
                c += a["adet"]
            if a["kaynak"] == sube:
                c -= a["adet"]
    return c


def siparis_toplami(depo, sube, gun_iso, kod, haric_no=None):
    t = 0
    for s in depo.siparisler:
        if s["durum"] == "aktif" and s["sube"] == sube and s["teslim"] == gun_iso and s["no"] != haric_no:
            for k in s["kalemler"]:
                if k["kod"] == kod:
                    t += k["adet"]
    return t


def kapasite_denetle(kat, depo, sube, gun, kalemler, haric_no=None):
    gi = gun.isoformat()
    for kod, adet in kalemler.items():
        if siparis_toplami(depo, sube, gi, kod, haric_no) + adet > gecerli_kapasite(kat, depo, sube, kod, gi):
            raise Hata("kapasite_asildi")


def yanit(s):
    return {
        "siparis_no": s["no"],
        "urun_kurus": s["urun_kurus"],
        "indirim_kurus": s["indirim_kurus"],
        "teslimat_kurus": s["teslimat_kurus"],
        "toplam_kurus": s["toplam_kurus"],
    }


def _hesapla(kat, depo, g, kalemler, abonelik, haric_no):
    satirlar, urun = fiyatla(kat, kalemler, g["tarih"])
    if abonelik:
        indirim = urun * 5 // 100
    elif g["kupon"]:
        indirim = kupon_indirimi(kat, depo, g["kupon"], g["telefon"], g["tarih"], urun, haric_no)
    else:
        indirim = 0
    ucret = teslimat_ucreti(g["teslimat"], urun, indirim)
    return satirlar, urun, indirim, ucret


def siparis_olustur(kat, depo, govde):
    g = govde_coz(govde, "siparis")
    sube, kalemler = sube_urun_denetle(kat, g["sube"], g["kalemler"])
    if kapali_mi(kat, g["tarih"]):
        raise Hata("kapali_gun")
    kesim_denetle(kat, [g["tarih"]], g["zaman"])
    satirlar, urun, indirim, ucret = _hesapla(kat, depo, g, kalemler, False, None)
    kapasite_denetle(kat, depo, sube, g["tarih"], kalemler)
    s = {
        "no": depo.sonraki("siparis", "S"),
        "musteri": g["musteri"],
        "telefon": g["telefon"],
        "sube": sube,
        "teslim": g["tarih"].isoformat(),
        "kalemler": satirlar,
        "urun_kurus": urun,
        "indirim_kurus": indirim,
        "teslimat_kurus": ucret,
        "toplam_kurus": urun - indirim + ucret,
        "kupon": g["kupon"],
        "teslimat": g["teslimat"],
        "adres": g["adres"],
        "abonelik_no": None,
        "durum": "aktif",
        "olusturma": g["zaman"].isoformat(),
    }
    depo.siparisler.append(s)
    depo.kaydet()
    return yanit(s)


def siparis_iptal(depo, no):
    s = depo.siparis(no)
    if s is None:
        raise Hata("bulunamadi")
    # KARAR: tekil iptalde kesim denetimi yok; zaten iptal edilmiş sipariş yeniden iptalde 200 döner.
    s["durum"] = "iptal"
    depo.kaydet()
    return {"siparis_no": s["no"], "durum": "iptal"}


def siparis_degistir(kat, depo, no, govde):
    s = depo.siparis(no)
    if s is None:
        raise Hata("bulunamadi")
    if s["durum"] == "iptal":
        raise Hata("iptal_edilmis")
    abonelik = s["abonelik_no"] is not None
    g = govde_coz(govde, "degistir", kupon_yasak=abonelik)
    g["telefon"] = s["telefon"]
    sube, kalemler = sube_urun_denetle(kat, s["sube"], g["kalemler"])
    if kapali_mi(kat, g["tarih"]):
        raise Hata("kapali_gun")
    eski = tarih_coz(s["teslim"])
    kesim_denetle(kat, [eski, g["tarih"]], g["zaman"])
    satirlar, urun, indirim, ucret = _hesapla(kat, depo, g, kalemler, abonelik, s["no"])
    kapasite_denetle(kat, depo, sube, g["tarih"], kalemler, s["no"])
    s.update({
        "teslim": g["tarih"].isoformat(),
        "kalemler": satirlar,
        "urun_kurus": urun,
        "indirim_kurus": indirim,
        "teslimat_kurus": ucret,
        "toplam_kurus": urun - indirim + ucret,
        "kupon": g["kupon"],
        "teslimat": g["teslimat"],
        "adres": g["adres"],
    })
    depo.kaydet()
    return yanit(s)


def abonelik_olustur(kat, depo, govde):
    g = govde_coz(govde, "abonelik")
    sube, kalemler = sube_urun_denetle(kat, g["sube"], g["kalemler"])
    gunler = [g["tarih"] + dt.timedelta(days=7 * i) for i in range(4)]
    if g["tarih"].weekday() == 0:
        raise Hata("kapali_gun")
    atlanan = [d for d in gunler if kat.tatil_mi(d)]
    aktif = [d for d in gunler if not kat.tatil_mi(d)]
    if not aktif:
        raise Hata("kapali_gun")
    kesim_denetle(kat, aktif, g["zaman"])
    for d in aktif:
        kapasite_denetle(kat, depo, sube, d, kalemler)
    a_no = depo.sonraki("abonelik", "A")
    cikan = []
    for d in aktif:
        gg = dict(g, tarih=d)
        satirlar, urun, indirim, ucret = _hesapla(kat, depo, gg, kalemler, True, None)
        s = {
            "no": depo.sonraki("siparis", "S"),
            "musteri": g["musteri"],
            "telefon": g["telefon"],
            "sube": sube,
            "teslim": d.isoformat(),
            "kalemler": satirlar,
            "urun_kurus": urun,
            "indirim_kurus": indirim,
            "teslimat_kurus": ucret,
            "toplam_kurus": urun - indirim + ucret,
            "kupon": None,
            "teslimat": g["teslimat"],
            "adres": g["adres"],
            "abonelik_no": a_no,
            "durum": "aktif",
            "olusturma": g["zaman"].isoformat(),
        }
        depo.siparisler.append(s)
        y = yanit(s)
        y["teslim_tarihi"] = s["teslim"]
        cikan.append({k: y[k] for k in ("siparis_no", "teslim_tarihi", "urun_kurus", "indirim_kurus", "teslimat_kurus", "toplam_kurus")})
    depo.abonelikler.append({"no": a_no, "sube": sube, "telefon": g["telefon"], "musteri": g["musteri"]})
    depo.kaydet()
    return {"abonelik_no": a_no, "siparisler": cikan, "atlanan_tarihler": [d.isoformat() for d in atlanan]}


def abonelik_iptal(kat, depo, no, govde):
    if depo.abonelik(no) is None:
        raise Hata("bulunamadi")
    # KARAR: gövde yok/boş = {}; geçerli JSON ama nesne değilse ya da zaman çözülemezse gecersiz_istek.
    if govde is None:
        govde = {}
    if not isinstance(govde, dict):
        raise Hata("gecersiz_istek")
    zaman = zaman_coz(govde.get("zaman"))
    secilen = [
        s for s in depo.siparisler
        if s["abonelik_no"] == no and s["durum"] == "aktif" and zaman < kat.kesim(tarih_coz(s["teslim"]))
    ]
    secilen.sort(key=lambda s: (s["teslim"], s["no"]))
    for s in secilen:
        s["durum"] = "iptal"
    depo.kaydet()
    return {"iptal_edilenler": [s["no"] for s in secilen]}


def aktarma_olustur(kat, depo, g):
    if not isinstance(g, dict):
        raise Hata("gecersiz_istek")
    for ad in ("kaynak", "hedef", "kod", "tarih"):
        if not isinstance(g.get(ad), str):
            raise Hata("gecersiz_istek")
    if not _adet_gecerli(g.get("adet")):
        raise Hata("gecersiz_istek")
    gun = tarih_coz(g["tarih"])
    if gun is None:
        raise Hata("gecersiz_istek")
    zaman = zaman_coz(g.get("zaman"))
    kaynak, hedef, kod = norm(g["kaynak"]), norm(g["hedef"]), norm(g["kod"])
    # KARAR: kaynak ile hedefin aynılığı normalize edilmiş koda göre ölçülür (" merkez " == "MERKEZ").
    if kaynak == hedef:
        raise Hata("gecersiz_istek")
    if kaynak not in kat.subeler or hedef not in kat.subeler:
        raise Hata("bilinmeyen_sube")
    # KARAR: aktarmada pasif ürün de siparişteki gibi bilinmeyen_urun sayılır.
    if kod not in kat.urunler or not kat.urunler[kod]["aktif"]:
        raise Hata("bilinmeyen_urun")
    if kapali_mi(kat, gun):
        raise Hata("kapali_gun")
    kesim_denetle(kat, [gun], zaman)
    gi = gun.isoformat()
    if gecerli_kapasite(kat, depo, kaynak, kod, gi) - g["adet"] < siparis_toplami(depo, kaynak, gi, kod):
        raise Hata("kapasite_asildi")
    a = {"no": depo.sonraki("aktarma", "T"), "kaynak": kaynak, "hedef": hedef, "kod": kod, "tarih": gi, "adet": g["adet"]}
    depo.aktarmalar.append(a)
    depo.kaydet()
    return {"aktarma_no": a["no"]}
