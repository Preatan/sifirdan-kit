"""Haftalık rapor: python3 -m firin.rapor --hafta 2026-W48 --cikti rapor.json"""
import argparse
import datetime as dt
import json
import os
import re
import sys

from .depo import Depo
from .ortak import Katalog, csv_oku, norm, tarih_coz, tarih_coz_gecmis, tl, yarim_yukari

_POZ = re.compile(r"[0-9]+")


def gecmis_oku(kat):
    """Geçmiş dosyayı sipariş listesine çevirir. (siparisler, atlanan_satir)"""
    siparisler = {}
    sira = []
    atlanan = 0
    goruldu = set()
    for r in csv_oku("gecmis_siparisler.csv"):
        no = r.get("siparis_no", "").strip()
        sube = norm(r.get("sube", ""))
        kod = norm(r.get("kod", ""))
        gun = tarih_coz_gecmis(r.get("teslim_tarihi", ""))
        adet = r.get("adet", "").strip()
        fiyat = r.get("birim_fiyat_kurus", "").strip()
        durum = r.get("durum", "").strip().lower()
        gecerli = (
            no != "" and sube in kat.subeler and kod in kat.urunler and gun is not None
            and _POZ.fullmatch(adet) and int(adet) > 0
            and _POZ.fullmatch(fiyat) and int(fiyat) > 0
            and durum in ("tamam", "iptal")
        )
        if not gecerli:
            atlanan += 1
            continue
        # KARAR: tekrar anahtarı (siparis_no, ürün kodu) yalnız geçerli satırlardan oluşur.
        if (no, kod) in goruldu:
            atlanan += 1
            continue
        goruldu.add((no, kod))
        if no not in siparisler:
            # KARAR: şube, teslim tarihi ve durum siparişin ilk geçerli satırından alınır.
            siparisler[no] = {"no": no, "sube": sube, "gun": gun, "iptal": durum == "iptal",
                              "kalemler": [], "indirim": 0, "teslimat": 0, "abonelik": False}
            sira.append(no)
        siparisler[no]["kalemler"].append((kod, int(adet), int(fiyat) * int(adet)))
    return [siparisler[n] for n in sira], atlanan


def sistem_oku(depo):
    cikti = []
    for s in depo.siparisler:
        cikti.append({
            "no": s["no"], "sube": s["sube"], "gun": tarih_coz(s["teslim"]), "iptal": s["durum"] != "aktif",
            "kalemler": [(k["kod"], k["adet"], k["adet"] * k["birim_fiyat_kurus"]) for k in s["kalemler"]],
            "indirim": s["indirim_kurus"], "teslimat": s["teslimat_kurus"], "abonelik": s["abonelik_no"] is not None,
        })
    return cikti


def kdv_ayristir(tutar, oran):
    return yarim_yukari(tutar * 100, 100 + oran)


def siparis_ciro(kat, s):
    """(kdv_dahil, kdv_haric)"""
    satirlar = {}
    for kod, adet, tutar in s["kalemler"]:
        satirlar[kod] = satirlar.get(kod, 0) + tutar
    urun = sum(satirlar.values())
    indirim = s["indirim"]
    pay = {k: (indirim * t // urun if urun else 0) for k, t in satirlar.items()}
    kalan = indirim - sum(pay.values())
    for k in sorted(satirlar, key=lambda k: (-satirlar[k], k)):
        if kalan <= 0:
            break
        pay[k] += 1
        kalan -= 1
    haric = sum(kdv_ayristir(t - pay[k], kat.urunler[k]["kdv"]) for k, t in satirlar.items())
    if s["teslimat"]:
        haric += kdv_ayristir(s["teslimat"], 20)
    return urun - indirim + s["teslimat"], haric


def hafta_coz(metin):
    m = re.fullmatch(r"([0-9]{4})-W([0-9]{2})", metin)
    if not m:
        return None
    try:
        pzt = dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
    except ValueError:
        return None
    return pzt, pzt + dt.timedelta(days=6)


def rapor_hesapla(kat, depo, hafta, bas, son):
    gecmis, atlanan = gecmis_oku(kat)
    tumu = [s for s in gecmis + sistem_oku(depo) if bas <= s["gun"] <= son]
    gecerli = [s for s in tumu if not s["iptal"]]
    adetler = {}
    r = {"hafta": hafta, "siparis_sayisi": len(gecerli), "iptal_sayisi": len(tumu) - len(gecerli),
         "ciro_kdv_dahil_kurus": 0, "ciro_kdv_haric_kurus": 0,
         "indirim_kurus": sum(s["indirim"] for s in gecerli),
         "teslimat_kurus": sum(s["teslimat"] for s in gecerli),
         "abonelik_siparis_sayisi": sum(1 for s in gecerli if s["abonelik"])}
    subeler = {k: {"siparis_sayisi": 0, "ciro_kdv_dahil_kurus": 0} for k in kat.subeler}
    for s in gecerli:
        dahil, haric = siparis_ciro(kat, s)
        r["ciro_kdv_dahil_kurus"] += dahil
        r["ciro_kdv_haric_kurus"] += haric
        subeler[s["sube"]]["siparis_sayisi"] += 1
        subeler[s["sube"]]["ciro_kdv_dahil_kurus"] += dahil
        for kod, adet, _ in s["kalemler"]:
            adetler[kod] = adetler.get(kod, 0) + adet
    ilk = sorted(adetler.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    r["en_cok_satan"] = [{"kod": k, "adet": a} for k, a in ilk]
    r["subeler"] = subeler
    r["atlanan_satir"] = atlanan
    return r


def markdown(r, kat):
    p = ["# Haftalık rapor: %s" % r["hafta"], "",
         "- Hafta (`hafta`): %s" % r["hafta"],
         "- Sipariş sayısı (`siparis_sayisi`): %d" % r["siparis_sayisi"],
         "- İptal sayısı (`iptal_sayisi`): %d" % r["iptal_sayisi"],
         "- Ciro, KDV dahil (`ciro_kdv_dahil_kurus`): %s" % tl(r["ciro_kdv_dahil_kurus"]),
         "- Ciro, KDV hariç (`ciro_kdv_haric_kurus`): %s" % tl(r["ciro_kdv_haric_kurus"]),
         "- İndirim (`indirim_kurus`): %s" % tl(r["indirim_kurus"]),
         "- Teslimat ücreti (`teslimat_kurus`): %s" % tl(r["teslimat_kurus"]),
         "- Abonelik sipariş sayısı (`abonelik_siparis_sayisi`): %d" % r["abonelik_siparis_sayisi"],
         "- Atlanan geçmiş satır (`atlanan_satir`): %d" % r["atlanan_satir"],
         "", "## En çok satan ürünler (`en_cok_satan`)", ""]
    if r["en_cok_satan"]:
        p += ["| Sıra | Kod | Ürün | Adet |", "|---|---|---|---|"]
        for i, e in enumerate(r["en_cok_satan"], 1):
            p.append("| %d | %s | %s | %d |" % (i, e["kod"], kat.urunler[e["kod"]]["ad"], e["adet"]))
    else:
        p.append("Bu hafta satış yok.")
    p += ["", "## Şubeler (`subeler`)", "", "| Şube | Sipariş sayısı | Ciro, KDV dahil |", "|---|---|---|"]
    for k, v in r["subeler"].items():
        p.append("| %s (%s) | %d | %s |" % (kat.subeler[k], k, v["siparis_sayisi"], tl(v["ciro_kdv_dahil_kurus"])))
    return "\n".join(p) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Haftalık rapor")
    ap.add_argument("--hafta", required=True)
    ap.add_argument("--cikti", required=True)
    a = ap.parse_args()
    aralik = hafta_coz(a.hafta)
    if aralik is None:
        ap.error("hafta YYYY-Www olmalı")
    kat = Katalog()
    r = rapor_hesapla(kat, Depo(), a.hafta, aralik[0], aralik[1])
    os.makedirs(os.path.dirname(os.path.abspath(a.cikti)), exist_ok=True)
    with open(a.cikti, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(os.path.splitext(a.cikti)[0] + ".md", "w", encoding="utf-8") as f:
        f.write(markdown(r, kat))
    return 0


if __name__ == "__main__":
    sys.exit(main())
