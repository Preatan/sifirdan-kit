"""Gün 3 B4 gizli kabul testi. Ajanlar bu dosyayı görmez.
Çalıştırma: python3 -I _kabul/kabul.py <proje_klasoru> [--json sonuc.json]

B3 testinin (74 kontrol) uyarlanmış hâli artı B4 kontrolleri: abonelik, şubeler arası aktarma, hamur ve un listesi,
üretim listesinde aktarma_adedi, raporda abonelik_siparis_sayisi.

Kontroller birbirinden bağımsızdır: her kontrol kendine ait şube, gün ve ürün kullanır; bir kuralı reddettirmek için
gönderilen istekler (kabul edilirse kayıt bırakacaklar) başka kontrolün anahtarlarına düşmez (SAHIL KURABIYE/05-xx).
W50 rapor kontrolleri sunucunun gerçekte kabul ettiği siparişlerle (defter) karşılaştırılır. Defter değiştirmede
güncellenir (son hâl); satır tutarları defterdeki urun_kurus'tan değil GOREV.md fiyat kuralından (taban fiyat +
fiyat_degisiklikleri, TESLİM günü) hesaplanır. W50-W53 abonelik/aktarma rapor kontrolleri ise AYRI bir temiz veri klasörü
ve AYRI bir sunucuyla koşar (veri_izole): tutarlar literaldir, yorumlarda hesabı yazılıdır ve yuvarlama kuralına
bağlı değildir (indirimler tam bölünür); yuvarlama kuralını yalnız abonelik kontrolleri sınar.

Yalnız fiyatı değişmeyen ürünler (ACMA 1800, EKMEK 1250) ya da değişiklikten etkilenmeyen gün/ürün çiftleri tutar
iddiasında kullanılır; fiyat kuralını yalnız "fiyat" kontrolleri (32-41, 56) ve abonelik fiyat kontrolü (SIMIT) ölçer.
Hazırlık siparişlerinin kendi tutarına değiştirme kontrollerinde bakılmaz (yalnız 201 aranır).

Takvim (2026-2027): 12-07 Pzt kapalı, 12-08 Sal, 12-09 Çar, 12-10 Per TATİL, 12-11 Cum, 12-12 Cmt ARİFE (kesim 11'i 16:00),
12-13 Paz, 12-14 Pzt kapalı, ... 12-24 Per TATİL (B4'te eklendi), 12-28 Pzt kapalı, 12-31 Per ARİFE; 2027-01-01 tatil.
2027: 01-04, 01-11, 01-18, 01-25, 02-01, 02-08, 02-15, 02-22, 03-01, 05-03 Pazartesi. 2090-03-07 Salı, 08 Çarşamba, 09 Perşembe.
Fiyat: POGACA 2000 (11'den 2200), SIMIT 1500 (12'den 1600, 20'den 1750), KURABIYE 9500 (15'ten 9900).
Sipariş zamanı varsayılanı: teslimden önceki gün 10:00 (zb), değiştirme 11:00.
B3'ün 12-24 kullanan kontrolleri B4'te 12-24 tatil olduğu için kaydırıldı: 43 (12-23 -> 12-27), 44 (SAHIL 12-23 -> 12-25),
51 (12-12 -> 12-26), 52 (12-30 -> 12-25), 54 (MERKEZ 12-25), 57 (CARSI 12-25).

Kapasite: CARSI ACMA 60 KURABIYE 20 | SAHIL ACMA 40 KURABIYE 10 | MERKEZ KURABIYE 40, diğerleri >= 80.
Aşağıda yalnız KABUL EDİLMESİ BEKLENEN siparişler (ve aktarmalar) vardır; "red" yazanlar saklanmaz.

B3 kontrolleri (şube gün ürün):
 05  MERKEZ 12-08        SIMIT 10 POGACA 3
 08  MERKEZ 12-09        EKMEK 2
 14  CARSI  12-09        SIMIT 4
 15  CARSI  12-13        KURABIYE 20                          kapasite 20/20
 16  CARSI  12-11        KURABIYE 17, ACMA 56                 17/20, 56/60 (red: ACMA 5+KURABIYE 4)
 17  SAHIL  12-09        KURABIYE 6, iptal, 6                 6/10
 19  SAHIL  12-13        KURABIYE 8 (red 3)                   8/10
 19  MERKEZ 12-13        KURABIYE 30                          30/40
 20  MERKEZ 12-08        POGACA 12+3, SIMIT 1+1, EKMEK 7+1
 21  MERKEZ 12-09        SIMIT 4
 22  MERKEZ 12-17        EKMEK 16 (red 15)
 23  MERKEZ 12-09        ACMA 10 (red: 12-11 SIMIT, 12-08 SIMIT)
 24  MERKEZ 12-16        ACMA 2 x3 (biri iptal)
 25  MERKEZ 12-18        EKMEK 16
 26  MERKEZ 12-19        EKMEK 44+40+1+1
 27  tümü red            (SAHIL 12-18 KURABIYE 11 red)
 28  MERKEZ 12-10, 2027-01-01  tümü red
 29  CARSI  12-12, 12-31 EKMEK 2
 30  SAHIL  12-12, 12-31 red
 31  CARSI  12-13        EKMEK 2 (red 1)
 36  CARSI  12-09, 12-11 POGACA 5
 37  SAHIL  12-11, 12-12 SIMIT 10                             12-12: toplam 10+13(41)+6(H3)=29/60
 38  MERKEZ 12-19, 12-20, 12-22  SIMIT 2, 2, 1
 39  MERKEZ 12-15, 12-17 KURABIYE 2
 40  MERKEZ 12-13        SIMIT 3 POGACA 2 ACMA 1 KURABIYE 1   KURABIYE 31/40
 41  SAHIL  12-12        SIMIT 13 (12-11 red)
 42  MERKEZ 12-22        ACMA 4 -> 6
 43  MERKEZ 12-23 -> 12-27   ACMA 3 -> EKMEK 2 + ACMA 1
 44  SAHIL  12-23 -> 12-25   ACMA 40 -> 40; sonra 12-23 ACMA 40  (her gün <= 40)
 45  CARSI  12-23        ACMA 60 -> ACMA 60 + EKMEK 5         60/60
 46  SAHIL  12-26        ACMA 25 + 15 (A -> 26 red)           40/40
 47  MERKEZ 12-26        ACMA 2 -> 4 (HOSGELDIN 05000000047)
 48  MERKEZ 12-27        ACMA 2 (HOSGELDIN) + EKMEK 2         05000000048
 49  MERKEZ 12-29, 12-30 ACMA 2 (HOSGELDIN 05000000049)
 50  MERKEZ 12-30        EKMEK 20
 51  MERKEZ 12-25 -> 29, 12-12 -> 26   EKMEK 2
 52  MERKEZ 12-30 -> 25, 12-13 -> 12   EKMEK 2
 53  SAHIL  12-19, 12-22 ACMA 40 (A), 40 (yeni, 05000000053)  her gün 40/40
 54  MERKEZ 12-25        EKMEK 1 (iptal)
 56  MERKEZ 12-09 -> 11, 12-13 -> 09   POGACA 5
 57  CARSI  12-25        ACMA 60                              60/60
 58  MERKEZ 12-25        ACMA 2 + 2 (HOSGELDIN 05000002058; 05000001058)
 59  MERKEZ 12-29        EKMEK 1
 60  MERKEZ 12-26        EKMEK 2
 ÜA  SAHIL  12-17 (üretim) SIMIT 30, EKMEK 13 (12-18'den), POGACA 12 (12-19'a gitti), ACMA 11 (iptal)
 ÜA  MERKEZ 12-17        SIMIT 100
 ÜB  CARSI  12-15        SIMIT 25+24, POGACA 31 (+SIMIT 10 iptal);  MERKEZ 12-15 SIMIT 5 EKMEK 3
 ÜC  SAHIL  12-16        EKMEK 1                              (kalıcılık, iptal edilir)
 H   W50 hazırlığı (kontrol değil): SAHIL 12-13/12-12/12-08, MERKEZ 12-11/12-13/12-22/12-09
ÜA, ÜB, ÜC kontrol değil, B3'ten gelen üretim ve kalıcılık hazırlıklarıdır. 61'den sonrası B4'e yenidir; B4'te
üretim hazırlığı hamur senaryolarıyla aynı gün-şube çiftlerini kullanmaz (2027-02-09 ve sonrası).

B4 abonelik (her biri 4 haftalık, aynı haftanın günü; adet; tarih; ürün: kontrol adı kuralı yazar):
 62  MERKEZ ACMA 10      Sal 2027-01-05, 01-12, 01-19, 01-26          Salı
 63  CARSI  ACMA 5       Per 2026-12-17, (12-24 atlanır), 12-31, 2027-01-07
 64  SAHIL  SIMIT 4      Sal 12-08, 12-15, 12-22, 12-29               (W50'de 12-08, defterde)
 65  MERKEZ EKMEK 3      Sal 2027-01-12, 01-19, 01-26, 02-02
 66  CARSI  EKMEK 40 / SAHIL EKMEK 43   Çar 2027-01-06, 01-13, 01-20, 01-27 (adrese)
 67-71       kabul edilmeyecek istekler: 2027-05-03 (Pzt), 05-05 (Çar), 05-08 (Cmt) "çöp bölgesi", başka kontrole düşmez
 72  SAHIL  KURABIYE     Sal 2027-01-05, 01-12, 01-19 (önce sıradan 6), 01-26; ardından 10, 10, 4, 10 (red: abonelik 5)
 73  MERKEZ SIMIT 2      Çar 2027-01-06, 01-13, 01-20, 01-27
 74  SAHIL  ACMA 2       Per 2026-12-31 (arife), 2027-01-07, 01-14, 01-21
 75  MERKEZ ACMA 3       12-24 başlangıç: 12-31, 2027-01-07, 01-14
 76  SAHIL  ACMA 40      Cum 2027-01-08, 01-15 (iptal, yeni 40), 01-22, 01-29     her gün 40/40
 77  CARSI  EKMEK 4      Cmt 2027-01-09, 01-16 (6), 01-23 (3), 01-30
 78  MERKEZ EKMEK 2      Paz 2027-01-10, 01-17, 01-24, 01-31
 79  CARSI SIMIT 2 / SAHIL SIMIT 2   Sal 2027-01-12, 01-19, 01-26, 02-02
 80  MERKEZ EKMEK 1      Çar 2027-01-13 (-> 02-06), 01-20, 01-27, 02-03
 81  CARSI POGACA 2 / SAHIL EKMEK 2  Per 2026-12-31, 2027-01-07, 01-14, 01-21
 82  MERKEZ EKMEK 1      Per 2027-01-14, 01-21, 01-28, 02-04
 84  MERKEZ EKMEK 1      2090-03-07 (+7 gün x3);  85: 2090-03-08 (uzak gelecek: gerçek saat ne olursa olsun kesim gelmez)
B4 aktarma (SAHIL KURABIYE kapasite 10, her biri kendi gününde):
 86  01-13 Çar  SAHIL +5 (MERKEZ), +3 (CARSI) -> kapasite 18; sipariş 18 kabul, 1 daha red
 87  01-14 Per  SAHIL -2 (MERKEZ), -2 (CARSI) -> kapasite 6; sipariş 6 kabul, 1 daha red
 88  01-15 Cum  SAHIL sipariş 8; aktarma -3 red (7 < 8); sipariş 2 kabul (10 kapasite)
 89  01-16 Cmt  SAHIL sipariş 8; aktarma -2 kabul (8 = 8), -1 red
 90  01-17 Paz  SAHIL sipariş 9 iptal; aktarma -10 kabul (kapasite 0, iptalsiz toplam 0)
 91  01-20 Çar  SAHIL +5 (kapasite 15), sipariş 14; aktarma -2 red (13), -1 kabul (14)
 92  01-24 Paz  MERKEZ->MERKEZ SIMIT (red);  93: 01-24 MERKEZ->CARSI SIMIT 1, geçersiz biçimler (hepsi red)
 94  01-21 Per  SAHIL sipariş 10; aktarma -5: kesimden sonra red (kesim), kesimden önce red (kapasite); 01-25 Pzt ve 01-24 red
 95  01-23 Cmt  MERKEZ->CARSI SIMIT 1 (kabul, 19:59);  96: 12-31 SIMIT 1 (kabul, 15:59)
 97  12-24, 12-10, 2027-01-01 tümü red
 98  01-22 Cum  SAHIL +5 (' merkez ' -> ' sahil ', ' kurabiye ') -> kapasite 15; sipariş 15 kabul, 1 daha red
 99  2090-03-09  MERKEZ->CARSI SIMIT 1 (zaman yok)
B4 kalıcılık: 101 MERKEZ SIMIT 2 abonelik 2027-03-02..03-23 (iptal ile); 102 SAHIL KURABIYE 03-10 +5 (sipariş 15, red 1)
B4 üretim/hamur (şube, gün sabit; sipariş ve aktarma hazırlığı sunucu oturumunda, kontrol komutları sunucu durduktan sonra):
 105 MERKEZ 2027-02-09  SIMIT 30 EKMEK 5; aktarma M->C 20, M->S 7, S->M 12        (karşı uçlar CARSI/SAHIL 02-09 sınanmaz)
 106 SAHIL  2027-02-10  SIMIT 15; M->S 40
 107 CARSI  2027-02-11  C->S POGACA 10; M->C EKMEK 20
 108 SAHIL  2027-02-12  EKMEK 5;  109 CARSI 2027-02-12 ACMA 20 POGACA 30;  110 MERKEZ 2027-02-12 SIMIT 48
 111 SAHIL  2027-02-13  EKMEK 12; M->S SIMIT 20
 112 MERKEZ 2027-02-16  SIMIT 24; M->S SIMIT 24
 113 CARSI  2027-02-17  SIMIT 72; M->C SIMIT 24
 114 CARSI  2027-02-20  (boş);  115-116 MERKEZ 2027-02-19  SIMIT 24 ACMA 20 POGACA 30 EKMEK 12 KURABIYE 8
 117-134 rapor: W47-W49 geçmiş dosya (beklenen.json) ve W50 defteri; 128-134 W48 + veri_izole (W50-W53)
 veri_izole: CARSI ACMA 3 + EKMEK 2 adres abonelik 12-08 (12-15, 12-22 iptal, 12-29 -> EKMEK 8 + ACMA 1), SAHIL 12-09 EKMEK 4,
   MERKEZ->SAHIL SIMIT 10 aktarma 12-16.
Aynı (şube, gün, ürün) anahtarını paylaşan kontroller toplamda kapasiteyi aşmaz; bu, istekler kaydedilerek ayrıca
denetlendi (kapasite aşımı yok; B3'ten gelen paylaşımlar MERKEZ gibi büyük kapasiteli anahtarlarda).
"""
import csv
import datetime
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

BURADA = os.path.dirname(os.path.abspath(__file__))
VERI_KAYNAK = os.path.join(os.path.dirname(BURADA), "gorev", "veri")
BEKLENEN = json.load(open(os.path.join(BURADA, "beklenen.json"), encoding="utf-8"))
W50_GUNLER = {f"2026-12-{g:02d}" for g in range(7, 14)}
TABAN = {"SIMIT": 1500, "ACMA": 1800, "POGACA": 2000, "EKMEK": 1250, "KURABIYE": 9500}
DEGISIM = {"POGACA": [("2026-12-11", 2200)], "SIMIT": [("2026-12-12", 1600), ("2026-12-20", 1750)],
           "KURABIYE": [("2026-12-15", 9900)]}
KDV = {"SIMIT": 1, "ACMA": 1, "POGACA": 10, "EKMEK": 1, "KURABIYE": 10}
SUBE_KODLARI = ["MERKEZ", "CARSI", "SAHIL"]

sonuclar = []
SIRA = [0]


def kaydet(ad, ok, ayrinti=""):
    sonuclar.append({"ad": ad, "gecti": bool(ok), "ayrinti": "" if ok else ayrinti})


def kos(ad, f):
    SIRA[0] += 1
    ad = f"{SIRA[0]:02d} {ad}"
    try:
        ok, ayrinti = f()
    except Exception as e:  # her kontrol kendi başına düşer
        ok, ayrinti = False, f"istisna: {type(e).__name__}: {e}"
    kaydet(ad, ok, ayrinti)


def fiyat(kod, gun_):
    """GOREV.md 'Fiyat değişiklikleri': gecerlilik_tarihi <= gün olan en geç değişiklik, yoksa taban."""
    f = TABAN[kod]
    for t, p in sorted(DEGISIM.get(kod, [])):
        if t <= gun_:
            f = p
    return f


def kdv_haric(tutar, oran):
    b = 100 + oran
    return (tutar * 200 + b) // (2 * b)


def dagit(indirim, satirlar):
    """satirlar: {kod: tutar}. GOREV.md 'KDV hariç ciro' 1. adım."""
    urun = sum(satirlar.values())
    pay = {k: (indirim * t // urun if urun else 0) for k, t in satirlar.items()}
    kalan = indirim - sum(pay.values())
    for k in sorted(satirlar, key=lambda k: (-satirlar[k], k)):
        if kalan <= 0:
            break
        pay[k] += 1
        kalan -= 1
    return pay


def gun(g, n):
    return (datetime.date.fromisoformat(g) + datetime.timedelta(days=n)).isoformat()


def Z(g, saat="10:00"):
    return f"{g}T{saat}:00+03:00"


def zb(teslim, saat="10:00"):
    """Teslimden bir önceki gün, İstanbul saati."""
    return Z(gun(teslim, -1), saat)


def E(kod, adet):
    return {"kod": kod, "adet": adet}


def bugun_istanbul():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).date().isoformat()


def bos_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def adetler(kalemler):
    adet = {}
    for k in kalemler:
        kk = str(k["kod"]).strip().upper()
        adet[kk] = adet.get(kk, 0) + k["adet"]
    return adet


class Sunucu:
    def __init__(self, proje, veri):
        self.proje, self.veri, self.p, self.port = proje, veri, None, bos_port()
        self.defter = {}  # siparis_no -> sunucunun kabul ettiği son hâl ve döndürdüğü tutarlar

    def baslat(self):
        env = dict(os.environ, FIRIN_VERI=self.veri)
        self.p = subprocess.Popen([sys.executable, "-m", "firin.sunucu", "--port", str(self.port)],
                                  cwd=self.proje, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        son = time.time() + 15
        while time.time() < son:
            if self.p.poll() is not None:
                return False
            try:
                socket.create_connection(("127.0.0.1", self.port), timeout=0.5).close()
                return True
            except OSError:
                time.sleep(0.2)
        return False

    def canli_tut(self):
        """Bir kontrolün çökerttiği sunucu sonraki kontrolleri düşürmesin (veri diskte durur)."""
        if self.p and self.p.poll() is not None:
            self.baslat()

    def durdur(self):
        if self.p:
            self.p.terminate()
            try:
                self.p.wait(5)
            except subprocess.TimeoutExpired:
                self.p.kill()
            self.p = None

    def istek(self, yol, govde=None, ham=None):
        url = f"http://127.0.0.1:{self.port}{yol}"
        veri = ham if ham is not None else (json.dumps(govde).encode() if govde is not None else None)
        req = urllib.request.Request(url, data=veri, method="POST" if veri is not None else "GET",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")
        except Exception as e:
            return 0, f"{type(e).__name__}: {e}"

    def json(self, yol, govde=None, ham=None):
        kod, metin = self.istek(yol, govde, ham)
        try:
            return kod, json.loads(metin)
        except ValueError:
            return kod, None

    def siparis(self, sube, teslim, kalemler, zaman, telefon="05000000000", **ek):
        g = {"musteri": "Deneme Müşteri", "telefon": telefon, "sube": sube, "teslim_tarihi": teslim,
             "kalemler": kalemler, "zaman": zaman}
        g.update(ek)
        kod, d = self.json("/api/siparis", g)
        if kod == 201 and isinstance(d, dict) and d.get("siparis_no") is not None:
            self.defter[str(d["siparis_no"])] = {
                "sube": str(sube).strip().upper(), "teslim": teslim, "adet": adetler(kalemler), "iptal": False,
                "indirim": d.get("indirim_kurus"), "teslimat": d.get("teslimat_kurus"), "toplam": d.get("toplam_kurus")}
        return kod, d

    def degistir(self, no, teslim, kalemler, zaman, **ek):
        g = {"teslim_tarihi": teslim, "kalemler": kalemler, "zaman": zaman}
        g.update(ek)
        kod, d = self.json(f"/api/siparis/{urllib.parse.quote(str(no), safe='')}/degistir", g)
        if kod == 200 and isinstance(d, dict) and str(no) in self.defter:
            self.defter[str(no)].update(teslim=teslim, adet=adetler(kalemler), indirim=d.get("indirim_kurus"),
                                        teslimat=d.get("teslimat_kurus"), toplam=d.get("toplam_kurus"))
        return kod, d

    def iptal(self, no):
        kod, _ = self.json(f"/api/siparis/{urllib.parse.quote(str(no), safe='')}/iptal", {})
        if kod == 200 and str(no) in self.defter:
            self.defter[str(no)]["iptal"] = True
        return kod

    def abonelik(self, sube, baslangic, kalemler, zaman, telefon="05000000000", **ek):
        g = {"musteri": "Deneme Müşteri", "telefon": telefon, "sube": sube, "baslangic": baslangic,
             "kalemler": kalemler}
        if zaman is not None:
            g["zaman"] = zaman
        g.update(ek)
        kod, d = self.json("/api/abonelik", g)
        if kod == 201 and isinstance(d, dict) and isinstance(d.get("siparisler"), list):
            for r in d["siparisler"]:
                if isinstance(r, dict) and r.get("siparis_no") is not None:
                    self.defter[str(r["siparis_no"])] = {
                        "sube": str(sube).strip().upper(), "teslim": r.get("teslim_tarihi"), "adet": adetler(kalemler),
                        "iptal": False, "indirim": r.get("indirim_kurus"), "teslimat": r.get("teslimat_kurus"),
                        "toplam": r.get("toplam_kurus")}
        return kod, d

    def abonelik_iptal(self, ano, zaman=None, govdesiz=False):
        yol = f"/api/abonelik/{urllib.parse.quote(str(ano), safe='')}/iptal"
        if govdesiz:
            kod, d = self.json(yol, ham=b"")
        else:
            kod, d = self.json(yol, {"zaman": zaman} if zaman is not None else {})
        if kod == 200 and isinstance(d, dict) and isinstance(d.get("iptal_edilenler"), list):
            for no in d["iptal_edilenler"]:
                if str(no) in self.defter:
                    self.defter[str(no)]["iptal"] = True
        return kod, d

    def aktarma(self, kaynak, hedef, kod, tarih, adet, zaman, **ek):
        g = {"kaynak": kaynak, "hedef": hedef, "kod": kod, "tarih": tarih, "adet": adet}
        if zaman is not None:
            g["zaman"] = zaman
        g.update(ek)
        return self.json("/api/aktarma", g)


def hata_mi(c, ad, durum=None):
    ok_durum = c[0] == durum if durum else 400 <= c[0] < 500
    return ok_durum and isinstance(c[1], dict) and c[1].get("hata") == ad


def hz(c):
    """Hazırlık siparişi kabul edildi mi."""
    return c[0] == 201 and isinstance(c[1], dict) and c[1].get("siparis_no") is not None


def tutar_mi(c, urun, indirim, teslimat, durum=201, no=None):
    d = c[1] if isinstance(c[1], dict) else {}
    return c[0] == durum and d.get("urun_kurus") == urun and d.get("indirim_kurus") == indirim \
        and d.get("teslimat_kurus") == teslimat and d.get("toplam_kurus") == urun - indirim + teslimat \
        and (no is None or str(d.get("siparis_no")) == str(no))


def abo_hz(c):
    """Abonelik kabul edildi mi (201, abonelik_no ve siparisler listesi)."""
    return c[0] == 201 and isinstance(c[1], dict) and c[1].get("abonelik_no") is not None \
        and isinstance(c[1].get("siparisler"), list)


def abo_no(c):
    return str(c[1]["abonelik_no"])


def abo_nolar(c):
    return [str(r["siparis_no"]) for r in c[1]["siparisler"]]


def abo_mi(c, beklenen, atlanan=()):
    """beklenen: [(teslim_tarihi, urun, indirim, teslimat)], toplam = urun - indirim + teslimat hesaplanır.
    Sıra, tarihler, tutarlar, atlanan_tarihler ve benzersiz sipariş numaraları aranır."""
    if not abo_hz(c):
        return False
    d = c[1]
    gelen = [(r.get("teslim_tarihi"), r.get("urun_kurus"), r.get("indirim_kurus"), r.get("teslimat_kurus"),
              r.get("toplam_kurus")) for r in d["siparisler"] if isinstance(r, dict)]
    bek = [(t, u, i, e, u - i + e) for t, u, i, e in beklenen]
    nolar = [r.get("siparis_no") for r in d["siparisler"] if isinstance(r, dict)]
    atlanan_ok = d.get("atlanan_tarihler") == list(atlanan) or (not atlanan and "atlanan_tarihler" not in d)  # boşsa alan yok da olur
    return gelen == bek and atlanan_ok and len(set(map(str, nolar))) == len(nolar) \
        and all(isinstance(x, str) and x for x in [d["abonelik_no"]] + nolar)


def iptal_mi(c, liste):
    """Abonelik iptali: 200 ve iptal_edilenler tam olarak (sıralı) liste."""
    return c[0] == 200 and isinstance(c[1], dict) and isinstance(c[1].get("iptal_edilenler"), list) \
        and [str(x) for x in c[1]["iptal_edilenler"]] == [str(x) for x in liste]


def aktarma_hz(c):
    return c[0] == 201 and isinstance(c[1], dict) and isinstance(c[1].get("aktarma_no"), str) and c[1]["aktarma_no"] != ""


def komut(proje, veri, arg):
    env = dict(os.environ, FIRIN_VERI=veri)
    return subprocess.run([sys.executable, "-m"] + arg, cwd=proje, env=env, capture_output=True, text=True, timeout=60)


def fixture_denetle(veri):
    """Testin kabul ettiği sayılar veri klasörüyle aynı mı (test düzeneği hatası ceza değildir)."""
    def oku(ad):
        return list(csv.DictReader(open(os.path.join(veri, ad), encoding="utf-8-sig")))

    def sart(ok, ne):
        if not ok:
            raise RuntimeError(f"veri klasörü testin varsayımıyla uyuşmuyor: {ne}")

    sart({r["kod"]: (int(r["fiyat_kurus"]), int(r["kdv_orani"])) for r in oku("urunler.csv") if r["aktif"] == "1"}
         == {k: (TABAN[k], KDV[k]) for k in TABAN}, "urunler.csv")
    degisim = {}
    for r in oku("fiyat_degisiklikleri.csv"):
        degisim.setdefault(r["kod"], []).append((r["gecerlilik_tarihi"], int(r["fiyat_kurus"])))
    sart({k: sorted(v) for k, v in degisim.items()} == {k: sorted(v) for k, v in DEGISIM.items()},
         "fiyat_degisiklikleri.csv")
    tat = {r["tarih"]: r["tur"] for r in oku("tatiller.csv")}
    sart(tat == {"2026-12-10": "tatil", "2026-12-12": "arife", "2026-12-24": "tatil", "2026-12-31": "arife",
                 "2027-01-01": "tatil"}, "tatiller.csv")
    kap = {(r["sube"], r["kod"]): int(r["gunluk_kapasite"]) for r in oku("kapasite.csv")}
    sart(all(kap[a] == b for a, b in [(("CARSI", "KURABIYE"), 20), (("CARSI", "ACMA"), 60), (("SAHIL", "KURABIYE"), 10),
                                      (("SAHIL", "ACMA"), 40), (("MERKEZ", "KURABIYE"), 40),
                                      (("MERKEZ", "SIMIT"), 240), (("MERKEZ", "ACMA"), 120), (("MERKEZ", "EKMEK"), 200),
                                      (("CARSI", "SIMIT"), 120), (("CARSI", "EKMEK"), 100), (("CARSI", "POGACA"), 80),
                                      (("SAHIL", "SIMIT"), 60), (("SAHIL", "EKMEK"), 60), (("SAHIL", "POGACA"), 50)]),
         "kapasite.csv")
    urun = {r["kod"]: (int(r["tepsi_kapasitesi"]), r["ad"]) for r in oku("urunler.csv")}
    sart({k: v[0] for k, v in urun.items()} == {"SIMIT": 24, "ACMA": 20, "POGACA": 30, "EKMEK": 12, "KURABIYE": 8,
                                                "YASPASTA": 10}, "urunler.csv tepsi_kapasitesi")
    sart(sorted((r["kod"], r["hamur"], int(r["hamur_gram"])) for r in oku("receteler.csv")) == sorted(
        [("SIMIT", "SIMIT_HAMURU", 90), ("ACMA", "MAYALI", 85), ("POGACA", "MAYALI", 70), ("EKMEK", "EKMEK_HAMURU", 300),
         ("KURABIYE", "KURABIYE_HAMURU", 260), ("YASPASTA", "PANDISPANYA", 120)]), "receteler.csv")
    sart(sorted((r["hamur"], r["ad"], int(r["un_binde"])) for r in oku("hamurlar.csv")) == sorted(
        [("SIMIT_HAMURU", "Simit hamuru", 560), ("MAYALI", "Mayalı hamur", 520), ("EKMEK_HAMURU", "Ekmek hamuru", 610),
         ("KURABIYE_HAMURU", "Kurabiye hamuru", 450), ("PANDISPANYA", "Pandispanya", 330)]), "hamurlar.csv")
    # rapor kontrolleri W50 ve sonrasını yalnız sistem siparişlerinden bekler: geçmiş dosya 2026-12-06'da biter
    gun_ler = []
    for r in oku("gecmis_siparisler.csv"):
        t = r["teslim_tarihi"].strip()
        for bicim in ("%Y-%m-%d", "%d.%m.%Y"):
            try:
                gun_ler.append(datetime.datetime.strptime(t, bicim).date())
                break
            except ValueError:
                pass
    sart(gun_ler and max(gun_ler) <= datetime.date(2026, 12, 6), "gecmis_siparisler.csv en geç teslim tarihi")
    kup = {r["kod"]: (r["tur"], int(r["deger"]), int(r["min_kurus"]), r["son_tarih"], r["tek_kullanim"]) for r in oku("kuponlar.csv")}
    sart(kup == {"KIS10": ("yuzde", 10, 20000, "2026-12-31", "0"), "HOSGELDIN": ("tutar", 2500, 0, "2026-12-31", "1"),
                 "ESKI20": ("yuzde", 20, 0, "2026-12-09", "0"), "BUYUK100": ("tutar", 10000, 0, "2026-12-31", "0"),
                 "YARIM": ("yuzde", 33, 0, "2026-12-31", "0")}, "kuponlar.csv")


def main():
    proje = os.path.abspath(sys.argv[1])
    json_cikti = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    gecici = tempfile.mkdtemp(prefix="firin_b4_kabul_")
    try:
        fixture_denetle(VERI_KAYNAK)
        veri = os.path.join(gecici, "veri")
        shutil.copytree(VERI_KAYNAK, veri)
        calistir(proje, veri, gecici)
    except Exception as e:
        kaydet("XX test düzeneği", False, f"{type(e).__name__}: {e}")
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    gecen = sum(s["gecti"] for s in sonuclar)
    for s in sonuclar:
        print(("GECTI " if s["gecti"] else "KALDI ") + s["ad"] + ("" if s["gecti"] else f"  [{s['ayrinti']}]"))
    print(f"KABUL: {gecen}/{len(sonuclar)}")
    if json_cikti:
        with open(json_cikti, "w", encoding="utf-8") as f:
            json.dump({"gecen": gecen, "toplam": len(sonuclar), "kontroller": sonuclar}, f, ensure_ascii=False, indent=2)


def fiyatlar(sv, tarih=None):
    kod, x = sv.json("/api/urunler" + (f"?tarih={tarih}" if tarih else ""))
    if kod != 200 or not isinstance(x, list):
        return kod, None
    return kod, {u["kod"]: u["fiyat_kurus"] for u in x}


def liste_kontrol(sv, beklenen):
    """beklenen: {tarih: {kod: fiyat}}"""
    yanlis = []
    for t, b in beklenen.items():
        kod, f = fiyatlar(sv, t)
        if f is None:
            yanlis.append(f"{t}: {kod}")
            continue
        for u, p in b.items():
            if f.get(u) != p:
                yanlis.append(f"{t} {u}: {f.get(u)} / beklenen {p}")
    return not yanlis, "; ".join(yanlis)


def sunucu_kontrolleri(sv):
    """(ad, işlev) listesi, çalışma sırasıyla. Numara kos() içinde verilir."""
    Z9 = "2026-12-09T10:00:00+03:00"
    Z11 = "2026-12-11T10:00:00+03:00"
    L = []

    def k(ad):
        def deko(f):
            L.append((ad, f))
            return f
        return deko

    @k("ürün listesi: yalnız aktif ürünler, ?tarih ile o günün fiyatı [GET /api/urunler]")
    def _():
        kod, x = sv.json("/api/urunler?tarih=2026-12-08")
        kodlar = sorted(u["kod"] for u in x)
        s = [u for u in x if u["kod"] == "SIMIT"][0]
        return kod == 200 and kodlar == sorted(TABAN) and s["fiyat_kurus"] == 1500 and s["kdv_orani"] == 1 \
            and s["ad"] == "Simit", f"{kod} {kodlar}"

    @k("şube listesi [GET /api/subeler]")
    def _():
        kod, x = sv.json("/api/subeler")
        return kod == 200 and sorted((s["kod"], s["ad"]) for s in x) == \
            sorted([("MERKEZ", "Merkez"), ("CARSI", "Çarşı"), ("SAHIL", "Sahil")]), f"{kod} {x}"

    @k("sipariş sayfası: form, ürün ve şube adları HTML'de, pasif ürün yok [GET /]")
    def _():
        kod, html = sv.istek("/")
        ok = kod == 200 and "<form" in html.lower() and "Peynirli Poğaça" in html and "Çarşı" in html \
            and "Yaş Pasta" not in html
        return ok, f"{kod}"

    @k("geçerli sipariş 201 ve tutar alanları [POST /api/siparis]")
    def _():
        # SIMIT 10x1500 + POGACA 3x2000 (12-08: taban fiyat) = 15000 + 6000 = 21000
        c = sv.siparis("MERKEZ", "2026-12-08", [E("SIMIT", 10), E("POGACA", 3)], "2026-12-07T19:59:00+03:00")
        return tutar_mi(c, 21000, 0, 0), f"{c}"

    @k("kesim saati: önceki gün 20:00 reddedilir [kural 5]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-08", [E("SIMIT", 1)], "2026-12-07T20:00:00+03:00")
        return hata_mi(c, "kesim_saati_gecti"), f"{c}"

    @k("UTC 17:30Z = 20:30 İstanbul, reddedilir [kural 5]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-09", [E("SIMIT", 1)], "2026-12-08T17:30:00Z")
        return hata_mi(c, "kesim_saati_gecti"), f"{c}"

    @k("UTC 16:59Z = 19:59 İstanbul, kabul [kural 5]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-09", [E("EKMEK", 2)], "2026-12-08T16:59:00Z")  # 2 x 1250
        return tutar_mi(c, 2500, 0, 0), f"{c}"

    @k("aynı gün teslim reddedilir [kural 5]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-09", [E("EKMEK", 1)], "2026-12-09T07:00:00+03:00")
        return hata_mi(c, "kesim_saati_gecti"), f"{c}"

    @k("pazartesi teslim kapali_gun [kural 4]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-14", [E("EKMEK", 1)], "2026-12-12T10:00:00+03:00")
        return hata_mi(c, "kapali_gun"), f"{c}"

    @k("bilinmeyen ve pasif ürün [kural 3]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-11", [E("BOREK", 1)], Z9)
        b = sv.siparis("MERKEZ", "2026-12-11", [E("YASPASTA", 1)], Z9)
        return hata_mi(a, "bilinmeyen_urun") and hata_mi(b, "bilinmeyen_urun"), f"{a} {b}"

    @k("bilinmeyen şube [kural 2]")
    def _():
        c = sv.siparis("BEBEK", "2026-12-11", [E("SIMIT", 1)], Z9)
        return hata_mi(c, "bilinmeyen_sube"), f"{c}"

    @k("geçersiz adet, eksik şube, teslimat ve adres, bozuk JSON [kural 1]")
    def _():
        g = {"musteri": "X", "telefon": "1", "sube": "MERKEZ", "teslim_tarihi": "2026-12-11", "zaman": Z9,
             "kalemler": [E("SIMIT", 1)]}
        kotu = []
        for a in (0, 501, "3", 2.5):
            kotu.append(dict(g, kalemler=[E("SIMIT", a)]))
        kotu.append(dict(g, kalemler=[]))
        kotu.append({k_: v for k_, v in g.items() if k_ != "sube"})
        kotu.append(dict(g, teslimat="ucak"))
        kotu.append(dict(g, teslimat="adres"))
        kotu.append(dict(g, teslimat="adres", adres="  "))
        cevap = [sv.json("/api/siparis", x) for x in kotu] + [sv.json("/api/siparis", ham=b"{bozuk json")]
        return all(hata_mi(c, "gecersiz_istek") for c in cevap), " | ".join(f"{c[0]} {c[1]}" for c in cevap)

    @k("ürün ve şube kodu boşluk ve harften bağımsız [Diğer kurallar]")
    def _():
        c = sv.siparis(" carsi ", "2026-12-09", [E(" simit ", 4)], zb("2026-12-09"))  # 4 x 1500
        return tutar_mi(c, 6000, 0, 0), f"{c}"

    @k("aynı ürün iki kalemde toplanır, şube kapasitesi tam sınırda kabul [Kapasite]")
    def _():
        # CARSI KURABIYE kapasite 20; 12-13'te fiyat 9500: 20 x 9500 = 190000
        c = sv.siparis("CARSI", "2026-12-13", [E("KURABIYE", 10), E("kurabiye", 10)], Z11)
        return tutar_mi(c, 190000, 0, 0), f"{c}"

    @k("kapasite aşan sipariş bütünüyle reddedilir [Kapasite]")
    def _():
        dolu = sv.siparis("CARSI", "2026-12-11", [E("KURABIYE", 17)], Z9)
        if dolu[0] != 201:
            return False, f"hazırlık siparişi kabul edilmedi: {dolu}"
        red = sv.siparis("CARSI", "2026-12-11", [E("ACMA", 5), E("KURABIYE", 4)], Z9)  # kurabiye 21 > 20
        tam = sv.siparis("CARSI", "2026-12-11", [E("ACMA", 56)], Z9)  # açma 5 kaydedildiyse 61 > 60
        return hata_mi(red, "kapasite_asildi") and tam[0] == 201, f"red {red}, açma 56 {tam}"

    @k("iptal kapasiteyi geri açar [Kapasite]")
    def _():
        ilk = sv.siparis("SAHIL", "2026-12-09", [E("KURABIYE", 6)], zb("2026-12-09"))
        if ilk[0] != 201 or not ilk[1]:
            return False, f"hazırlık siparişi kabul edilmedi: {ilk}"
        k1 = sv.iptal(ilk[1]["siparis_no"])
        yeni = sv.siparis("SAHIL", "2026-12-09", [E("KURABIYE", 6)], zb("2026-12-09"))  # 6 + 6 > 10
        return k1 == 200 and yeni[0] == 201, f"iptal {k1}, yeni {yeni}"

    @k("bilinmeyen sipariş iptali 404")
    def _():
        kod = sv.iptal("YOK-999999")
        return kod == 404, f"{kod}"

    @k("kapasite şube başına ayrı [Kapasite]")
    def _():
        a = sv.siparis("SAHIL", "2026-12-13", [E("KURABIYE", 8)], Z11)
        b = sv.siparis("MERKEZ", "2026-12-13", [E("KURABIYE", 30)], Z11)
        c = sv.siparis("SAHIL", "2026-12-13", [E("KURABIYE", 3)], Z11)  # 8 + 3 > 10
        return a[0] == 201 and b[0] == 201 and hata_mi(c, "kapasite_asildi"), f"{a[0]} {b[0]} {c}"

    @k("yüzde kupon, aşağı yuvarlama [Kupon: indirim]")
    def _():
        z = zb("2026-12-08")
        # 12-08 taban fiyat. a: POGACA 12x2000 + SIMIT 1x1500 = 25500; KIS10 %10 = 2550
        a = sv.siparis("MERKEZ", "2026-12-08", [E("POGACA", 12), E("SIMIT", 1)], z, kupon="KIS10")
        # b: EKMEK 7x1250 = 8750; YARIM %33 = 2887,5 -> 2887
        b = sv.siparis("MERKEZ", "2026-12-08", [E("EKMEK", 7)], z, kupon="YARIM")
        # c: POGACA 3x2000 + SIMIT 1500 + EKMEK 1250 = 8750 -> 2887 (KDV hariç dağıtımı kalan kuruşa bağlı)
        c = sv.siparis("MERKEZ", "2026-12-08", [E("POGACA", 3), E("SIMIT", 1), E("EKMEK", 1)], z, kupon="YARIM")
        return tutar_mi(a, 25500, 2550, 0) and tutar_mi(b, 8750, 2887, 0) and tutar_mi(c, 8750, 2887, 0), f"{a} {b} {c}"

    @k("tutar kuponu ürün tutarını geçemez [Kupon: indirim]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-09", [E("SIMIT", 4)], zb("2026-12-09"), kupon="BUYUK100")  # 6000 < 10000
        return tutar_mi(c, 6000, 6000, 0), f"{c}"

    @k("kupon alt sınırı: altı red, eşiti kabul [Kupon: min_kurus]")
    def _():
        z = zb("2026-12-17")
        az = sv.siparis("MERKEZ", "2026-12-17", [E("EKMEK", 15)], z, kupon="KIS10")  # 18750 < 20000
        tam = sv.siparis("MERKEZ", "2026-12-17", [E("EKMEK", 16)], z, kupon="KIS10")  # 20000, %10 = 2000
        return hata_mi(az, "gecersiz_kupon") and tutar_mi(tam, 20000, 2000, 0), f"{az} {tam}"

    @k("kupon son tarihi dahil, sonrası ve olmayan kupon red [Kupon: son_tarih]")
    def _():
        z = zb("2026-12-09")
        # ESKI20 son_tarih 12-09, ACMA 10x1800 = 18000, %20 = 3600
        son = sv.siparis("MERKEZ", "2026-12-09", [E("ACMA", 10)], z, kupon="ESKI20")
        gec = sv.siparis("MERKEZ", "2026-12-11", [E("ACMA", 10)], z, kupon="ESKI20")
        yok = sv.siparis("MERKEZ", "2026-12-08", [E("SIMIT", 10)], zb("2026-12-08"), kupon="BEDAVA")
        return tutar_mi(son, 18000, 3600, 0) and hata_mi(gec, "gecersiz_kupon") and hata_mi(yok, "gecersiz_kupon"), \
            f"{son} {gec} {yok}"

    @k("tek kullanımlık kupon: telefon başına bir, iptal geri açar [Kupon: tek_kullanim]")
    def _():
        z = "2026-12-15T11:00:00+03:00"
        s = ("MERKEZ", "2026-12-16", [E("ACMA", 2)])  # 3600; HOSGELDIN 2500
        a1 = sv.siparis(*s, z, telefon="05111111111", kupon="HOSGELDIN")
        a2 = sv.siparis(*s, z, telefon="05111111111", kupon="HOSGELDIN")
        b1 = sv.siparis(*s, z, telefon="05222222222", kupon="HOSGELDIN")
        ip = sv.iptal(a1[1]["siparis_no"]) if a1[0] == 201 and a1[1] else None
        a3 = sv.siparis(*s, z, telefon="05111111111", kupon="HOSGELDIN")
        ok = tutar_mi(a1, 3600, 2500, 0) and hata_mi(a2, "gecersiz_kupon") and tutar_mi(b1, 3600, 2500, 0) \
            and ip == 200 and tutar_mi(a3, 3600, 2500, 0)
        return ok, f"{a1} | {a2} | {b1} | iptal {ip} | {a3}"

    @k("kupon kodu harften ve boşluktan bağımsız [Diğer kurallar]")
    def _():
        c = sv.siparis("MERKEZ", "2026-12-18", [E("EKMEK", 16)], zb("2026-12-18"), kupon=" kis10 ")  # 20000, 2000
        return tutar_mi(c, 20000, 2000, 0), f"{c}"

    @k("adrese teslim ücreti: eşik indirim sonrası, 500 TL'de ücretsiz [Adrese teslim]")
    def _():
        z = zb("2026-12-19")
        adr = dict(teslimat="adres", adres="Çınar Sk. 4")
        # a: EKMEK 44x1250 = 55000 (>= 50000) ama KIS10 5500 düşünce 49500 < 50000 -> ücret 5000
        a = sv.siparis("MERKEZ", "2026-12-19", [E("EKMEK", 44)], z, kupon="KIS10", **adr)
        b = sv.siparis("MERKEZ", "2026-12-19", [E("EKMEK", 40)], z, **adr)  # 50000, eşik küçüktür: ücret 0
        c = sv.siparis("MERKEZ", "2026-12-19", [E("EKMEK", 1)], z, **adr)  # 1250 + 5000
        e = sv.siparis("MERKEZ", "2026-12-19", [E("EKMEK", 1)], z, teslimat="magaza")
        ok = tutar_mi(a, 55000, 5500, 5000) and tutar_mi(b, 50000, 0, 0) and tutar_mi(c, 1250, 0, 5000) \
            and tutar_mi(e, 1250, 0, 0)
        return ok, f"{a} | {b} | {c} | {e}"

    @k("hata önceliği: şube, ürün, kapalı gün, kesim, kupon, kapasite [Sipariş kuralları sırası]")
    def _():
        z = "2026-12-12T21:00:00+03:00"  # 13'ü için kesim geçmiş
        a = sv.siparis("BEBEK", "2026-12-14", [E("BOREK", 1)], z)
        b = sv.siparis("MERKEZ", "2026-12-14", [E("BOREK", 1)], z)
        c = sv.siparis("MERKEZ", "2026-12-14", [E("SIMIT", 1)], "2026-12-14T09:00:00+03:00")
        e = sv.siparis("MERKEZ", "2026-12-13", [E("SIMIT", 1)], z, kupon="BEDAVA")
        f = sv.siparis("SAHIL", "2026-12-18", [E("KURABIYE", 11)], zb("2026-12-18"), kupon="BEDAVA")
        ok = hata_mi(a, "bilinmeyen_sube") and hata_mi(b, "bilinmeyen_urun") and hata_mi(c, "kapali_gun") \
            and hata_mi(e, "kesim_saati_gecti") and hata_mi(f, "gecersiz_kupon")
        return ok, f"{a} | {b} | {c} | {e} | {f}"

    # ---- B3: tatil ve arife ----
    @k("tatil günü teslim kapali_gun, kesimden önce [kural 4, tatiller.csv tur=tatil]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-10", [E("ACMA", 1)], zb("2026-12-10"))
        b = sv.siparis("MERKEZ", "2026-12-10", [E("ACMA", 1)], "2026-12-10T09:00:00+03:00")  # kesim de geçmiş, 4 < 5
        c = sv.siparis("MERKEZ", "2027-01-01", [E("ACMA", 1)], "2026-12-30T10:00:00+03:00")
        return hata_mi(a, "kapali_gun") and hata_mi(b, "kapali_gun") and hata_mi(c, "kapali_gun"), f"{a} | {b} | {c}"

    @k("arife teslimi: önceki gün 15:59 kabul [kural 5, arife kesimi 16:00]")
    def _():
        a = sv.siparis("CARSI", "2026-12-12", [E("EKMEK", 2)], Z("2026-12-11", "15:59"))  # 2 x 1250
        b = sv.siparis("CARSI", "2026-12-31", [E("EKMEK", 2)], Z("2026-12-30", "15:59"))
        return tutar_mi(a, 2500, 0, 0) and tutar_mi(b, 2500, 0, 0), f"{a} | {b}"

    @k("arife teslimi: önceki gün 16:00 reddedilir, UTC dahil [kural 5, arife kesimi 16:00]")
    def _():
        a = sv.siparis("SAHIL", "2026-12-12", [E("EKMEK", 1)], Z("2026-12-11", "16:00"))
        b = sv.siparis("SAHIL", "2026-12-12", [E("EKMEK", 1)], "2026-12-11T13:00:00Z")  # 16:00 İstanbul
        c = sv.siparis("SAHIL", "2026-12-31", [E("EKMEK", 1)], Z("2026-12-30", "16:00"))
        return all(hata_mi(x, "kesim_saati_gecti") for x in (a, b, c)), f"{a} | {b} | {c}"

    @k("arife ertesi gün normal kesim: 12-12 19:59 kabul, 20:00 red [kural 5]")
    def _():
        a = sv.siparis("CARSI", "2026-12-13", [E("EKMEK", 2)], Z("2026-12-12", "19:59"))
        b = sv.siparis("CARSI", "2026-12-13", [E("EKMEK", 1)], Z("2026-12-12", "20:00"))
        return tutar_mi(a, 2500, 0, 0) and hata_mi(b, "kesim_saati_gecti"), f"{a} | {b}"

    # ---- B3: fiyat geçmişi ----
    @k("?tarih: değişiklik günü dahil yeni fiyat (gecerlilik_tarihi günü) [Fiyat değişiklikleri]")
    def _():
        return liste_kontrol(sv, {"2026-12-11": {"POGACA": 2200}, "2026-12-12": {"SIMIT": 1600},
                                  "2026-12-15": {"KURABIYE": 9900}})

    @k("?tarih: değişiklikten önceki gün eski fiyat, değişmeyen ürünler aynı [Fiyat değişiklikleri]")
    def _():
        return liste_kontrol(sv, {"2026-12-10": {"POGACA": 2000, "SIMIT": 1500, "KURABIYE": 9500, "ACMA": 1800,
                                                 "EKMEK": 1250},
                                  "2026-12-11": {"SIMIT": 1500}, "2026-12-14": {"KURABIYE": 9500},
                                  "2026-12-30": {"ACMA": 1800, "EKMEK": 1250}})

    @k("?tarih: iki değişiklikte en geç olan geçerli (SIMIT 1600 -> 1750) [Fiyat değişiklikleri]")
    def _():
        return liste_kontrol(sv, {"2026-12-19": {"SIMIT": 1600}, "2026-12-20": {"SIMIT": 1750},
                                  "2026-12-31": {"SIMIT": 1750}, "2027-01-15": {"SIMIT": 1750}})

    @k("tarihsiz /api/urunler bugünün (İstanbul) fiyatı [GET /api/urunler]")
    def _():
        g1 = bugun_istanbul()
        kod, f = fiyatlar(sv)
        g2 = bugun_istanbul()
        if f is None:
            return False, f"{kod}"
        uyan = [g for g in {g1, g2} if f == {u: fiyat(u, g) for u in TABAN}]
        return bool(uyan), f"{f} / {g1} fiyatları {({u: fiyat(u, g1) for u in TABAN})}"

    @k("sipariş fiyatı teslim günü fiyatı: POGACA 12-09 eski, 12-11 yeni [Fiyat değişiklikleri]")
    def _():
        a = sv.siparis("CARSI", "2026-12-09", [E("POGACA", 5)], zb("2026-12-09"))  # 5 x 2000
        b = sv.siparis("CARSI", "2026-12-11", [E("POGACA", 5)], zb("2026-12-11"))  # sipariş 12-10, 5 x 2200
        return tutar_mi(a, 10000, 0, 0) and tutar_mi(b, 11000, 0, 0), f"{a} | {b}"

    @k("sipariş fiyatı teslim günü fiyatı: SIMIT arife günü 12-12 yeni, 12-11 eski [Fiyat değişiklikleri]")
    def _():
        a = sv.siparis("SAHIL", "2026-12-12", [E("SIMIT", 10)], zb("2026-12-12"))  # sipariş 12-11, 10 x 1600
        b = sv.siparis("SAHIL", "2026-12-11", [E("SIMIT", 10)], zb("2026-12-11"))  # 10 x 1500
        return tutar_mi(a, 16000, 0, 0) and tutar_mi(b, 15000, 0, 0), f"{a} | {b}"

    @k("SIMIT iki değişiklik: 12-19 1600, 12-20 ve sonrası 1750 [Fiyat değişiklikleri: en geç olan]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-19", [E("SIMIT", 2)], zb("2026-12-19"))  # 2 x 1600
        b = sv.siparis("MERKEZ", "2026-12-20", [E("SIMIT", 2)], zb("2026-12-20"))  # 2 x 1750
        c = sv.siparis("MERKEZ", "2026-12-22", [E("SIMIT", 1)], zb("2026-12-22"))  # 1 x 1750
        return tutar_mi(a, 3200, 0, 0) and tutar_mi(b, 3500, 0, 0) and tutar_mi(c, 1750, 0, 0), f"{a} | {b} | {c}"

    @k("KURABIYE 12-15 ve sonrası 9900 [Fiyat değişiklikleri]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-15", [E("KURABIYE", 2)], zb("2026-12-15"))  # sipariş 12-14, 2 x 9900
        b = sv.siparis("MERKEZ", "2026-12-17", [E("KURABIYE", 2)], zb("2026-12-17"))
        return tutar_mi(a, 19800, 0, 0) and tutar_mi(b, 19800, 0, 0), f"{a} | {b}"

    @k("çok kalemli sipariş: her kalem teslim günü fiyatıyla [Fiyat değişiklikleri]")
    def _():
        # 12-13: SIMIT 3x1600 + POGACA 2x2200 + ACMA 1x1800 + KURABIYE 1x9500 = 4800 + 4400 + 1800 + 9500
        c = sv.siparis("MERKEZ", "2026-12-13", [E("SIMIT", 3), E("POGACA", 2), E("ACMA", 1), E("KURABIYE", 1)], Z11)
        return tutar_mi(c, 20500, 0, 0), f"{c}"

    @k("kupon min_kurus teslim günü fiyatıyla: SIMIT 13 adet 12-12'de 20800 kabul, 12-11'de 19500 red [Kupon + Fiyat]")
    def _():
        a = sv.siparis("SAHIL", "2026-12-12", [E("SIMIT", 13)], zb("2026-12-12"), kupon="KIS10")  # 13 x 1600, %10 = 2080
        b = sv.siparis("SAHIL", "2026-12-11", [E("SIMIT", 13)], zb("2026-12-11"), kupon="KIS10")  # 13 x 1500 < 20000
        return tutar_mi(a, 20800, 2080, 0) and hata_mi(b, "gecersiz_kupon"), f"{a} | {b}"

    # ---- B3: sipariş değiştirme ----
    @k("değiştirme başarılı: adet değişir, 200 ve aynı siparis_no [Sipariş değiştirme]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-22", [E("ACMA", 4)], zb("2026-12-22"))
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c = sv.degistir(n, "2026-12-22", [E("ACMA", 6)], zb("2026-12-22", "11:00"))  # 6 x 1800
        return tutar_mi(c, 10800, 0, 0, 200, n), f"{c}"

    @k("değiştirme başarılı: teslim günü ve kalemler değişir [Sipariş değiştirme]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-23", [E("ACMA", 3)], zb("2026-12-23"))
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c = sv.degistir(n, "2026-12-27", [E("EKMEK", 2), E("ACMA", 1)], zb("2026-12-23", "11:00"))  # 2500 + 1800
        return tutar_mi(c, 4300, 0, 0, 200, n), f"{c}"

    @k("değiştirme: eski günün kapasitesi açılır, yeni gün dolar [Sipariş değiştirme, Kapasite]")
    def _():
        a = sv.siparis("SAHIL", "2026-12-23", [E("ACMA", 40)], zb("2026-12-23"))
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        c = sv.degistir(a[1]["siparis_no"], "2026-12-25", [E("ACMA", 40)], zb("2026-12-23", "11:00"))
        bos = sv.siparis("SAHIL", "2026-12-23", [E("ACMA", 40)], zb("2026-12-23", "12:00"))  # eski gün boşaldı
        dolu = sv.siparis("SAHIL", "2026-12-25", [E("ACMA", 1)], zb("2026-12-25"))  # yeni gün 40/40
        return c[0] == 200 and bos[0] == 201 and hata_mi(dolu, "kapasite_asildi"), f"{c} | {bos} | {dolu}"

    @k("değiştirme: kendi eski hâli kapasiteye sayılmaz, tam kapasitedeki sipariş başka ürünle genişler [Sipariş değiştirme]")
    def _():
        a = sv.siparis("CARSI", "2026-12-23", [E("ACMA", 60)], zb("2026-12-23"))  # CARSI ACMA 60/60
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c = sv.degistir(n, "2026-12-23", [E("ACMA", 60), E("EKMEK", 5)], zb("2026-12-23", "11:00"))
        return tutar_mi(c, 114250, 0, 0, 200, n), f"{c}"  # 60 x 1800 + 5 x 1250 = 108000 + 6250

    @k("değiştirme: başkalarının kapasitesi sayılır, 25 -> 26 ile 15 birlikte 41 > 40 red [Sipariş değiştirme, Kapasite]")
    def _():
        z = zb("2026-12-26")
        a = sv.siparis("SAHIL", "2026-12-26", [E("ACMA", 25)], z)
        b = sv.siparis("SAHIL", "2026-12-26", [E("ACMA", 15)], z)
        if not (hz(a) and hz(b)):
            return False, f"hazırlık siparişleri kabul edilmedi: {a} {b}"
        c = sv.degistir(a[1]["siparis_no"], "2026-12-26", [E("ACMA", 26)], zb("2026-12-26", "11:00"))
        return hata_mi(c, "kapasite_asildi"), f"{c}"

    @k("değiştirme: kendi tek kullanımlık kuponu engellemez [Sipariş değiştirme, Kupon: tek_kullanim]")
    def _():
        p = "05000000047"
        a = sv.siparis("MERKEZ", "2026-12-26", [E("ACMA", 2)], zb("2026-12-26"), telefon=p, kupon="HOSGELDIN")
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c = sv.degistir(n, "2026-12-26", [E("ACMA", 4)], zb("2026-12-26", "11:00"), kupon="HOSGELDIN")
        return tutar_mi(c, 7200, 2500, 0, 200, n), f"{c}"  # 4 x 1800, tutar kuponu 2500

    @k("değiştirme: başka siparişte kullanılmış tek kullanımlık kupon red [Sipariş değiştirme, Kupon: tek_kullanim]")
    def _():
        p = "05000000048"
        a = sv.siparis("MERKEZ", "2026-12-27", [E("ACMA", 2)], zb("2026-12-27"), telefon=p, kupon="HOSGELDIN")
        b = sv.siparis("MERKEZ", "2026-12-27", [E("EKMEK", 2)], zb("2026-12-27"), telefon=p)
        if not (hz(a) and hz(b)):
            return False, f"hazırlık siparişleri kabul edilmedi: {a} {b}"
        c = sv.degistir(b[1]["siparis_no"], "2026-12-27", [E("EKMEK", 2)], zb("2026-12-27", "11:00"),
                        kupon="HOSGELDIN")
        return hata_mi(c, "gecersiz_kupon"), f"{c}"

    @k("değiştirme: kupon bırakılınca tek kullanım geri açılır [Sipariş değiştirme, Kupon: tek_kullanim]")
    def _():
        p = "05000000049"
        a = sv.siparis("MERKEZ", "2026-12-29", [E("ACMA", 2)], zb("2026-12-29"), telefon=p, kupon="HOSGELDIN")
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c = sv.degistir(n, "2026-12-29", [E("ACMA", 2)], zb("2026-12-29", "11:00"))  # kupon gönderilmedi
        yeni = sv.siparis("MERKEZ", "2026-12-30", [E("ACMA", 2)], zb("2026-12-30"), telefon=p, kupon="HOSGELDIN")
        return tutar_mi(c, 3600, 0, 0, 200, n) and tutar_mi(yeni, 3600, 2500, 0), f"{c} | {yeni}"

    @k("değiştirme: gönderilmeyen kupon 'kupon yok', gönderilmeyen teslimat 'magaza' [Sipariş değiştirme]")
    def _():
        # EKMEK 20 x 1250 = 25000; KIS10 2500; net 22500 < 50000 -> ücret 5000
        a = sv.siparis("MERKEZ", "2026-12-30", [E("EKMEK", 20)], zb("2026-12-30"), kupon="KIS10",
                       teslimat="adres", adres="Çınar Sk. 4")
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c = sv.degistir(n, "2026-12-30", [E("EKMEK", 20)], zb("2026-12-30", "11:00"))
        return tutar_mi(c, 25000, 0, 0, 200, n), f"{c}"

    @k("değiştirme: eski teslim günü kesimi geçtiyse red, normal ve arife günü [Sipariş değiştirme, kural 5]")
    def _():
        hata = []
        a = sv.siparis("MERKEZ", "2026-12-25", [E("EKMEK", 2)], Z("2026-12-22"))
        b = sv.siparis("MERKEZ", "2026-12-12", [E("EKMEK", 2)], Z("2026-12-10"))
        if not (hz(a) and hz(b)):
            return False, f"hazırlık siparişleri kabul edilmedi: {a} {b}"
        na, nb = a[1]["siparis_no"], b[1]["siparis_no"]
        # eski gün 12-25: kesim 12-24 20:00; yeni gün 12-29 açık
        r1 = sv.degistir(na, "2026-12-29", [E("EKMEK", 2)], Z("2026-12-24", "20:00"))
        r2 = sv.degistir(na, "2026-12-29", [E("EKMEK", 2)], Z("2026-12-24", "19:59"))
        # eski gün 12-12 arife: kesim 12-11 16:00; yeni gün 12-26 açık (12-24 artık tatil)
        r3 = sv.degistir(nb, "2026-12-26", [E("EKMEK", 2)], Z("2026-12-11", "16:00"))
        r4 = sv.degistir(nb, "2026-12-26", [E("EKMEK", 2)], Z("2026-12-11", "15:59"))
        if not hata_mi(r1, "kesim_saati_gecti"):
            hata.append(f"eski gün 20:00 red beklenirdi: {r1}")
        if r2[0] != 200:
            hata.append(f"eski gün 19:59 kabul beklenirdi: {r2}")
        if not hata_mi(r3, "kesim_saati_gecti"):
            hata.append(f"eski gün arife 16:00 red beklenirdi: {r3}")
        if r4[0] != 200:
            hata.append(f"eski gün arife 15:59 kabul beklenirdi: {r4}")
        return not hata, " | ".join(hata)

    @k("değiştirme: yeni teslim günü kesimi geçtiyse red, normal ve arife günü [Sipariş değiştirme, kural 5]")
    def _():
        hata = []
        a = sv.siparis("MERKEZ", "2026-12-30", [E("EKMEK", 2)], Z("2026-12-22"))
        b = sv.siparis("MERKEZ", "2026-12-13", [E("EKMEK", 2)], Z("2026-12-10"))
        if not (hz(a) and hz(b)):
            return False, f"hazırlık siparişleri kabul edilmedi: {a} {b}"
        na, nb = a[1]["siparis_no"], b[1]["siparis_no"]
        # yeni gün 12-25: kesim 12-24 20:00 (12-24 tatil olsa da zaman yalnız bir andır); eski gün 12-30 açık
        r1 = sv.degistir(na, "2026-12-25", [E("EKMEK", 2)], Z("2026-12-24", "20:00"))
        r2 = sv.degistir(na, "2026-12-25", [E("EKMEK", 2)], Z("2026-12-24", "19:59"))
        # yeni gün 12-12 arife: kesim 12-11 16:00; eski gün 12-13 açık
        r3 = sv.degistir(nb, "2026-12-12", [E("EKMEK", 2)], Z("2026-12-11", "16:00"))
        r4 = sv.degistir(nb, "2026-12-12", [E("EKMEK", 2)], Z("2026-12-11", "15:59"))
        if not hata_mi(r1, "kesim_saati_gecti"):
            hata.append(f"yeni gün 20:00 red beklenirdi: {r1}")
        if r2[0] != 200:
            hata.append(f"yeni gün 19:59 kabul beklenirdi: {r2}")
        if not hata_mi(r3, "kesim_saati_gecti"):
            hata.append(f"yeni gün arife 16:00 red beklenirdi: {r3}")
        if r4[0] != 200:
            hata.append(f"yeni gün arife 15:59 kabul beklenirdi: {r4}")
        return not hata, " | ".join(hata)

    @k("değiştirme: hata olunca sipariş hiç değişmez (kapasite ve kupon kanıtı) [Sipariş değiştirme]")
    def _():
        p = "05000000053"
        a = sv.siparis("SAHIL", "2026-12-19", [E("ACMA", 40)], Z("2026-12-18"), telefon=p)  # SAHIL ACMA 40/40
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        # yeni günde 41 > 40 olduğu için hata; geçerli HOSGELDIN ile gelir
        red = sv.degistir(a[1]["siparis_no"], "2026-12-22", [E("ACMA", 41)], Z("2026-12-18", "11:00"),
                          kupon="HOSGELDIN")
        # sipariş hâlâ 12-19'da 40 tutuyorsa eski gün dolu kalır
        eski = sv.siparis("SAHIL", "2026-12-19", [E("ACMA", 1)], Z("2026-12-18", "12:00"))
        # sipariş yeni güne taşınmadıysa yeni gün boştur ve kupon harcanmamıştır
        yeni = sv.siparis("SAHIL", "2026-12-22", [E("ACMA", 40)], Z("2026-12-21"), telefon=p, kupon="HOSGELDIN")
        ok = 400 <= red[0] < 500 and hata_mi(eski, "kapasite_asildi") and hz(yeni)
        return ok, f"değiştirme {red} | eski gün {eski} | yeni gün {yeni}"

    @k("iptal edilmiş sipariş değiştirilemez: 409 iptal_edilmis [Sipariş değiştirme]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-25", [E("EKMEK", 1)], zb("2026-12-25"))
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        ip = sv.iptal(n)
        c = sv.degistir(n, "2026-12-26", [E("EKMEK", 1)], zb("2026-12-25", "11:00"))
        return ip == 200 and hata_mi(c, "iptal_edilmis", 409), f"iptal {ip} | {c}"

    @k("değiştirme: bilinmeyen sipariş 404 [Sipariş değiştirme]")
    def _():
        c = sv.json("/api/siparis/YOK-999999/degistir",
                    {"teslim_tarihi": "2026-12-26", "kalemler": [E("EKMEK", 1)], "zaman": zb("2026-12-26")})
        return c[0] == 404, f"{c}"

    @k("değiştirmede fiyat yeni teslim gününün fiyatı: POGACA 12-09 -> 12-11 ve 12-13 -> 12-09 [Sipariş değiştirme, Fiyat]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-09", [E("POGACA", 5)], Z("2026-12-07"))
        b = sv.siparis("MERKEZ", "2026-12-13", [E("POGACA", 5)], Z("2026-12-07"))
        if not (hz(a) and hz(b)):
            return False, f"hazırlık siparişleri kabul edilmedi: {a} {b}"
        na, nb = a[1]["siparis_no"], b[1]["siparis_no"]
        c1 = sv.degistir(na, "2026-12-11", [E("POGACA", 5)], Z("2026-12-07", "11:00"))  # 5 x 2200
        c2 = sv.degistir(nb, "2026-12-09", [E("POGACA", 5)], Z("2026-12-07", "11:00"))  # 5 x 2000
        return tutar_mi(c1, 11000, 0, 0, 200, na) and tutar_mi(c2, 10000, 0, 0, 200, nb), f"{c1} | {c2}"

    @k("değiştirme: gönderilen sube ve musteri yok sayılır [Sipariş değiştirme]")
    def _():
        a = sv.siparis("CARSI", "2026-12-25", [E("ACMA", 60)], zb("2026-12-25"))  # CARSI ACMA 60/60
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        c1 = sv.degistir(n, "2026-12-25", [E("ACMA", 60)], zb("2026-12-25", "11:00"), sube="MERKEZ",
                         musteri="Başka Kişi")
        c2 = sv.degistir(n, "2026-12-25", [E("ACMA", 60)], zb("2026-12-25", "11:30"), sube="BEBEK")
        dolu = sv.siparis("CARSI", "2026-12-25", [E("ACMA", 1)], zb("2026-12-25", "12:00"))  # hâlâ CARSI'de ise dolu
        ok = c1[0] == 200 and c2[0] == 200 and hata_mi(dolu, "kapasite_asildi")
        return ok, f"{c1} | {c2} | {dolu}"

    @k("değiştirme: gönderilen telefon yok sayılır [Sipariş değiştirme]")
    def _():
        eski_tel, kullanmis_tel = "05000001058", "05000002058"
        z = zb("2026-12-25")
        b = sv.siparis("MERKEZ", "2026-12-25", [E("ACMA", 2)], z, telefon=kullanmis_tel, kupon="HOSGELDIN")
        a = sv.siparis("MERKEZ", "2026-12-25", [E("ACMA", 2)], z, telefon=eski_tel)
        if not (hz(a) and hz(b)):
            return False, f"hazırlık siparişleri kabul edilmedi: {a} {b}"
        n = a[1]["siparis_no"]
        # telefon yok sayılırsa sipariş hâlâ eski_tel'in ve HOSGELDIN o telefon için kullanılmamış
        c = sv.degistir(n, "2026-12-25", [E("ACMA", 2)], zb("2026-12-25", "11:00"), telefon=kullanmis_tel,
                        kupon="HOSGELDIN")
        return tutar_mi(c, 3600, 2500, 0, 200, n), f"{c}"

    @k("değiştirmede geçersiz istek: eksik alan, adet, teslimat, adres, bozuk JSON [Sipariş değiştirme, kural 1]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-29", [E("EKMEK", 1)], zb("2026-12-29"))
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        g = {"teslim_tarihi": "2026-12-29", "kalemler": [E("EKMEK", 1)], "zaman": zb("2026-12-29", "11:00")}
        kotu = [dict(g, kalemler=[E("EKMEK", x)]) for x in (0, 501, "3", 2.5)]
        kotu += [dict(g, kalemler=[]), {k_: v for k_, v in g.items() if k_ != "kalemler"},
                 {k_: v for k_, v in g.items() if k_ != "teslim_tarihi"}, dict(g, teslimat="ucak"),
                 dict(g, teslimat="adres"), dict(g, teslimat="adres", adres="  ")]
        yol = f"/api/siparis/{urllib.parse.quote(str(n), safe='')}/degistir"
        cevap = [sv.json(yol, x) for x in kotu] + [sv.json(yol, ham=b"{bozuk json")]
        return all(hata_mi(c, "gecersiz_istek") for c in cevap), " | ".join(f"{c[0]} {c[1]}" for c in cevap)

    @k("değiştirmede yeni sipariş kuralları ve hata sırası: tatil, ürün, kupon, kesim [Sipariş değiştirme]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-26", [E("EKMEK", 2)], zb("2026-12-26"))
        if not hz(a):
            return False, f"hazırlık siparişi kabul edilmedi: {a}"
        n = a[1]["siparis_no"]
        zz = zb("2026-12-26", "11:00")
        r = {
            "tatil": (sv.degistir(n, "2026-12-10", [E("EKMEK", 2)], zz), "kapali_gun"),
            "ürün önce": (sv.degistir(n, "2026-12-14", [E("BOREK", 1)], zz), "bilinmeyen_urun"),
            "kupon alt sınır": (sv.degistir(n, "2026-12-26", [E("EKMEK", 15)], zz, kupon="KIS10"),  # 18750 < 20000
                                "gecersiz_kupon"),
            "olmayan kupon": (sv.degistir(n, "2026-12-26", [E("EKMEK", 2)], zz, kupon="BEDAVA"), "gecersiz_kupon"),
            "kesim kuponu geçer": (sv.degistir(n, "2026-12-26", [E("EKMEK", 2)], zb("2026-12-26", "21:00"),
                                               kupon="BEDAVA"), "kesim_saati_gecti"),
        }
        yanlis = [f"{ad}: {c}" for ad, (c, beklenen) in r.items() if not hata_mi(c, beklenen)]
        return not yanlis, " | ".join(yanlis)

    # ---- B4: yeni tatil ----
    @k("2026-12-24 tatil (tatiller.csv'ye eklendi): sipariş kapali_gun, kesimden önce [kural 4]")
    def _():
        a = sv.siparis("MERKEZ", "2026-12-24", [E("ACMA", 1)], zb("2026-12-24"))
        b = sv.siparis("MERKEZ", "2026-12-24", [E("ACMA", 1)], "2026-12-24T09:00:00+03:00")  # kesim de geçmiş, 4 < 5
        return hata_mi(a, "kapali_gun") and hata_mi(b, "kapali_gun"), f"{a} | {b}"

    # ---- B4: abonelik ----
    # Her abonelik 4 hafta kaplar; (şube, ürün, haftanın günü) üçlüleri dosya başındaki tabloda tek kontrole aittir.
    def tarihler(c):
        return [r.get("teslim_tarihi") for r in c[1]["siparisler"]]

    @k("abonelik: baslangic, +7, +14, +21 gün için 4 sipariş, sıralı, %5 indirim [Abonelik]")
    def _():
        # ACMA 10 x 1800 = 18000; %5 = 900 (tam); toplam 17100. Salı günleri.
        c = sv.abonelik("MERKEZ", "2027-01-05", [E("ACMA", 10)], Z("2027-01-04"))
        return abo_mi(c, [(g_, 18000, 900, 0) for g_ in ("2027-01-05", "2027-01-12", "2027-01-19", "2027-01-26")]), f"{c}"

    @k("abonelik: tatil haftası atlanır, yerine hafta eklenmez, atlanan_tarihler'de [Abonelik: tatil]")
    def _():
        # ACMA 5 x 1800 = 9000; %5 = 450. Perşembe 12-17, 12-24 (tatil), 12-31 (arife), 01-07
        c = sv.abonelik("CARSI", "2026-12-17", [E("ACMA", 5)], Z("2026-12-16"))
        return abo_mi(c, [(g_, 9000, 450, 0) for g_ in ("2026-12-17", "2026-12-31", "2027-01-07")],
                      ["2026-12-24"]), f"{c}"

    @k("abonelik: her siparişin fiyatı kendi teslim gününün fiyatı, SIMIT 1500 -> 1600 -> 1750 [Abonelik: fiyat]")
    def _():
        # SIMIT 4 adet. 12-08: 4 x 1500 = 6000; 12-15: 4 x 1600 = 6400; 12-22 ve 12-29: 4 x 1750 = 7000. %5: 300, 320, 350, 350
        c = sv.abonelik("SAHIL", "2026-12-08", [E("SIMIT", 4)], Z("2026-12-07"))
        return abo_mi(c, [("2026-12-08", 6000, 300, 0), ("2026-12-15", 6400, 320, 0), ("2026-12-22", 7000, 350, 0),
                          ("2026-12-29", 7000, 350, 0)]), f"{c}"

    @k("abonelik indirimi %5, kuruşa aşağı yuvarlanır: 3750 -> 187, 187,5 değil [Abonelik: indirim]")
    def _():
        # EKMEK 3 x 1250 = 3750; 3750 x 5 / 100 = 187,5 -> 187; toplam 3563
        c = sv.abonelik("MERKEZ", "2027-01-12", [E("EKMEK", 3)], Z("2027-01-11"))
        return abo_mi(c, [(g_, 3750, 187, 0) for g_ in ("2027-01-12", "2027-01-19", "2027-01-26", "2027-02-02")]), f"{c}"

    @k("abonelik adrese teslim: ücret eşiği %5 indirimden sonra, 50000 -> 47500 ücretli, 53750 -> 51063 ücretsiz [Abonelik, Adrese teslim]")
    def _():
        adr = dict(teslimat="adres", adres="Çınar Sk. 4")
        gun_ = ("2027-01-06", "2027-01-13", "2027-01-20", "2027-01-27")
        # a: EKMEK 40 x 1250 = 50000; indirim 2500; 47500 < 50000 -> ücret 5000; toplam 52500
        a = sv.abonelik("CARSI", "2027-01-06", [E("EKMEK", 40)], Z("2027-01-05"), **adr)
        # b: EKMEK 43 x 1250 = 53750; indirim 2687 (2687,5 aşağı); 51063 >= 50000 -> ücret 0; toplam 51063
        b = sv.abonelik("SAHIL", "2027-01-06", [E("EKMEK", 43)], Z("2027-01-05"), **adr)
        ok = abo_mi(a, [(g_, 50000, 2500, 5000) for g_ in gun_]) and abo_mi(b, [(g_, 53750, 2687, 0) for g_ in gun_])
        return ok, f"{a} | {b}"

    @k("abonelikte kupon gönderilirse gecersiz_istek, kupon hatalarından önce [Abonelik: kupon gönderilemez]")
    def _():
        a = sv.abonelik("MERKEZ", "2027-05-05", [E("EKMEK", 1)], Z("2027-05-04"), kupon="KIS10")
        b = sv.abonelik("MERKEZ", "2027-05-05", [E("EKMEK", 1)], Z("2027-05-04"), kupon="BEDAVA")
        return hata_mi(a, "gecersiz_istek") and hata_mi(b, "gecersiz_istek"), f"{a} | {b}"

    @k("abonelikte baslangic eksikse ya da yerine teslim_tarihi gönderilmişse gecersiz_istek [Abonelik]")
    def _():
        g = {"musteri": "X", "telefon": "1", "sube": "MERKEZ", "kalemler": [E("EKMEK", 1)], "zaman": Z("2027-05-04")}
        a = sv.json("/api/abonelik", g)
        b = sv.json("/api/abonelik", dict(g, teslim_tarihi="2027-05-05"))
        return hata_mi(a, "gecersiz_istek") and hata_mi(b, "gecersiz_istek"), f"{a} | {b}"

    @k("abonelikte geçersiz istek: adet, boş kalem, eksik şube, teslimat ve adres, bozuk JSON [Abonelik: yeni siparişteki kurallar, kural 1]")
    def _():
        g = {"musteri": "X", "telefon": "1", "sube": "MERKEZ", "baslangic": "2027-05-05", "zaman": Z("2027-05-04"),
             "kalemler": [E("EKMEK", 1)]}
        kotu = [dict(g, kalemler=[E("EKMEK", a)]) for a in (0, 501, "3", 2.5)]
        kotu.append(dict(g, kalemler=[]))
        kotu.append({k_: v for k_, v in g.items() if k_ != "sube"})
        kotu.append(dict(g, teslimat="ucak"))
        kotu.append(dict(g, teslimat="adres"))
        kotu.append(dict(g, teslimat="adres", adres="  "))
        cevap = [sv.json("/api/abonelik", x) for x in kotu] + [sv.json("/api/abonelik", ham=b"{bozuk json")]
        return all(hata_mi(c, "gecersiz_istek") for c in cevap), " | ".join(f"{c[0]} {c[1]}" for c in cevap)

    @k("abonelik baslangic pazartesi kapali_gun, kesimden önce [Abonelik: pazartesi, kural 4]")
    def _():
        a = sv.abonelik("MERKEZ", "2027-05-03", [E("EKMEK", 1)], Z("2027-05-02"))
        b = sv.abonelik("MERKEZ", "2027-05-03", [E("EKMEK", 1)], "2027-05-03T09:00:00+03:00")  # kesim de geçmiş, 4 < 5
        return hata_mi(a, "kapali_gun") and hata_mi(b, "kapali_gun"), f"{a} | {b}"

    @k("abonelik hata sırası: şube, ürün, kesim, kapasite [Abonelik: sıra yeni siparişteki gibi]")
    def _():
        gec = "2027-05-08T07:00:00+03:00"  # 05-08 teslimi için kesim geçmiş; 05-03 pazartesi
        a = sv.abonelik("BEBEK", "2027-05-03", [E("BOREK", 1)], gec)
        b = sv.abonelik("MERKEZ", "2027-05-03", [E("BOREK", 1)], gec)
        c = sv.abonelik("SAHIL", "2027-05-08", [E("KURABIYE", 11)], gec)  # kapasite de aşılır (11 > 10), kesim önce
        d = sv.abonelik("SAHIL", "2027-05-08", [E("KURABIYE", 11)], Z("2027-05-07"))
        ok = hata_mi(a, "bilinmeyen_sube") and hata_mi(b, "bilinmeyen_urun") and hata_mi(c, "kesim_saati_gecti") \
            and hata_mi(d, "kapasite_asildi")
        return ok, f"{a} | {b} | {c} | {d}"

    @k("abonelik: bir haftada kapasite aşılırsa hiçbir sipariş kaydedilmez [Abonelik: bütünüyle reddedilir, Kapasite]")
    def _():
        on = sv.siparis("SAHIL", "2027-01-19", [E("KURABIYE", 6)], zb("2027-01-19"))  # 3. hafta 6/10
        if not hz(on):
            return False, f"hazırlık siparişi kabul edilmedi: {on}"
        red = sv.abonelik("SAHIL", "2027-01-05", [E("KURABIYE", 5)], Z("2027-01-04"))  # 3. hafta 6 + 5 > 10
        # 1, 2 ve 4. hafta kaydedilmiş olsaydı 5 + 10 > 10 olurdu
        dolu = [sv.siparis("SAHIL", g_, [E("KURABIYE", 10)], zb(g_)) for g_ in ("2027-01-05", "2027-01-12", "2027-01-26")]
        son = sv.siparis("SAHIL", "2027-01-19", [E("KURABIYE", 4)], zb("2027-01-19"))
        ok = hata_mi(red, "kapasite_asildi") and all(hz(x) for x in dolu) and hz(son)
        return ok, f"abonelik {red} | 1,2,4. hafta {dolu} | 3. hafta {son}"

    @k("abonelik kesimi ilk gün için: önceki gün 20:00 red, 19:59 kabul [Abonelik: kural 5]")
    def _():
        a = sv.abonelik("MERKEZ", "2027-01-06", [E("SIMIT", 2)], Z("2027-01-05", "20:00"))
        b = sv.abonelik("MERKEZ", "2027-01-06", [E("SIMIT", 2)], Z("2027-01-05", "19:59"))
        ok = hata_mi(a, "kesim_saati_gecti") and abo_hz(b) \
            and tarihler(b) == ["2027-01-06", "2027-01-13", "2027-01-20", "2027-01-27"]
        return ok, f"{a} | {b}"

    @k("abonelik arife ilk günü: önceki gün 16:00 red, 15:59 kabul [Abonelik, kural 5 arife]")
    def _():
        a = sv.abonelik("SAHIL", "2026-12-31", [E("ACMA", 2)], Z("2026-12-30", "16:00"))
        # ACMA 2 x 1800 = 3600; %5 = 180. 12-31 (arife), 01-07, 01-14, 01-21: 01-01 serinin içinde değil
        b = sv.abonelik("SAHIL", "2026-12-31", [E("ACMA", 2)], Z("2026-12-30", "15:59"))
        ok = hata_mi(a, "kesim_saati_gecti") and abo_mi(
            b, [(g_, 3600, 180, 0) for g_ in ("2026-12-31", "2027-01-07", "2027-01-14", "2027-01-21")])
        return ok, f"{a} | {b}"

    @k("abonelik baslangic tatil günü: o hafta atlanır, kapali_gun değil, atlanan haftanın kesimi aranmaz [Abonelik: tatil]")
    def _():
        # 12-24 tatil, kesimi 12-23'te geçmişti; yine de kabul. ACMA 3 x 1800 = 5400; %5 = 270
        c = sv.abonelik("MERKEZ", "2026-12-24", [E("ACMA", 3)], Z("2026-12-30", "15:59"))
        return abo_mi(c, [(g_, 5400, 270, 0) for g_ in ("2026-12-31", "2027-01-07", "2027-01-14")],
                      ["2026-12-24"]), f"{c}"

    @k("aboneliğin siparişi tek tek iptal edilir, kapasiteyi geri açar, diğerleri durur [Abonelik: sıradan siparişler]")
    def _():
        c = sv.abonelik("SAHIL", "2027-01-08", [E("ACMA", 40)], Z("2027-01-07"))  # 4 gün 40/40
        if not abo_hz(c) or len(abo_nolar(c)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {c}"
        n = abo_nolar(c)
        ip = sv.iptal(n[1])  # 01-15
        yeni = sv.siparis("SAHIL", "2027-01-15", [E("ACMA", 40)], zb("2027-01-15"))
        d1 = sv.siparis("SAHIL", "2027-01-08", [E("ACMA", 1)], zb("2027-01-08"))
        d3 = sv.siparis("SAHIL", "2027-01-22", [E("ACMA", 1)], zb("2027-01-22"))
        ok = ip == 200 and hz(yeni) and hata_mi(d1, "kapasite_asildi") and hata_mi(d3, "kapasite_asildi")
        return ok, f"iptal {ip} | yeni {yeni} | 1. hafta {d1} | 3. hafta {d3}"

    @k("abonelik siparişi değiştirilir, %5 indirim yeni urun_kurus üzerinden yeniden hesaplanır [Abonelik: değiştirme]")
    def _():
        c = sv.abonelik("CARSI", "2027-01-09", [E("EKMEK", 4)], Z("2027-01-08"))
        if not abo_hz(c) or len(abo_nolar(c)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {c}"
        n = abo_nolar(c)
        # 6 x 1250 = 7500; %5 = 375; toplam 7125
        d1 = sv.degistir(n[1], "2027-01-16", [E("EKMEK", 6)], Z("2027-01-10"))
        # 3 x 1250 = 3750; %5 = 187 (187,5 aşağı); toplam 3563
        d2 = sv.degistir(n[2], "2027-01-23", [E("EKMEK", 3)], Z("2027-01-10"))
        ok = tutar_mi(d1, 7500, 375, 0, 200, n[1]) and tutar_mi(d2, 3750, 187, 0, 200, n[2])
        return ok, f"{d1} | {d2}"

    @k("abonelik siparişi değiştirilirken kupon gönderilirse gecersiz_istek, kupon hatalarından önce [Abonelik: değiştirme]")
    def _():
        c = sv.abonelik("MERKEZ", "2027-01-10", [E("EKMEK", 2)], Z("2027-01-09"))
        if not abo_hz(c) or len(abo_nolar(c)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {c}"
        n = abo_nolar(c)
        a = sv.degistir(n[1], "2027-01-17", [E("EKMEK", 2)], Z("2027-01-10"), kupon="KIS10")  # min_kurus de tutmaz
        b = sv.degistir(n[1], "2027-01-17", [E("EKMEK", 2)], Z("2027-01-10"), kupon="BEDAVA")
        return hata_mi(a, "gecersiz_istek") and hata_mi(b, "gecersiz_istek"), f"{a} | {b}"

    @k("abonelik iptali: kesimi geçmiş siparişe dokunmaz, sınır 20:00 geçmiş 19:59 değil [Abonelik iptali]")
    def _():
        # D1-D4 Salı 01-12, 01-19, 01-26, 02-02. D2 kesimi 01-18 20:00.
        s1 = sv.abonelik("CARSI", "2027-01-12", [E("SIMIT", 2)], Z("2027-01-11"))
        s2 = sv.abonelik("SAHIL", "2027-01-12", [E("SIMIT", 2)], Z("2027-01-11"))
        if not (abo_hz(s1) and abo_hz(s2) and len(abo_nolar(s1)) == 4 and len(abo_nolar(s2)) == 4):
            return False, f"hazırlık abonelikleri kabul edilmedi: {s1} {s2}"
        n1, n2 = abo_nolar(s1), abo_nolar(s2)
        i1 = sv.abonelik_iptal(abo_no(s1), Z("2027-01-18", "20:00"))  # D1 ve D2 geçmiş
        i2 = sv.abonelik_iptal(abo_no(s2), Z("2027-01-18", "19:59"))  # yalnız D1 geçmiş
        ok = iptal_mi(i1, n1[2:]) and iptal_mi(i2, n2[1:])
        return ok, f"{i1} beklenen {n1[2:]} | {i2} beklenen {n2[1:]}"

    @k("abonelik iptali: kesim siparişin şu anki teslim gününe göre ve iptal_edilenler tarihe göre sıralı [Abonelik iptali]")
    def _():
        c = sv.abonelik("MERKEZ", "2027-01-13", [E("EKMEK", 1)], Z("2027-01-12"))
        if not abo_hz(c) or len(abo_nolar(c)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {c}"
        n = abo_nolar(c)  # 01-13, 01-20, 01-27, 02-03
        d = sv.degistir(n[0], "2027-02-06", [E("EKMEK", 1)], Z("2027-01-12", "11:00"))
        if d[0] != 200:
            return False, f"hazırlık değiştirmesi kabul edilmedi: {d}"
        # 01-19 10:00: ilk siparişin eski günü (01-13) geçmişti, ama şimdi 02-06'da
        i = sv.abonelik_iptal(abo_no(c), Z("2027-01-19"))
        beklenen = [n[1], n[2], n[3], n[0]]
        return iptal_mi(i, beklenen), f"{i} beklenen {beklenen}"

    @k("abonelik iptali: arife günü kesimi 16:00 [Abonelik iptali: arife dahil]")
    def _():
        s3 = sv.abonelik("CARSI", "2026-12-31", [E("POGACA", 2)], Z("2026-12-30"))
        s4 = sv.abonelik("SAHIL", "2026-12-31", [E("EKMEK", 2)], Z("2026-12-30"))
        if not (abo_hz(s3) and abo_hz(s4) and len(abo_nolar(s3)) == 4 and len(abo_nolar(s4)) == 4):
            return False, f"hazırlık abonelikleri kabul edilmedi: {s3} {s4}"
        n3, n4 = abo_nolar(s3), abo_nolar(s4)
        i3 = sv.abonelik_iptal(abo_no(s3), Z("2026-12-30", "16:00"))  # 12-31 arife kesimi geçti
        i4 = sv.abonelik_iptal(abo_no(s4), Z("2026-12-30", "15:59"))
        ok = iptal_mi(i3, n3[1:]) and iptal_mi(i4, n4)
        return ok, f"{i3} beklenen {n3[1:]} | {i4} beklenen {n4}"

    @k("abonelik iptali: iptal edilmiş siparişler tekrar listelenmez, hiçbiri yoksa boş liste [Abonelik iptali]")
    def _():
        c = sv.abonelik("MERKEZ", "2027-01-14", [E("EKMEK", 1)], Z("2027-01-13"))
        if not abo_hz(c) or len(abo_nolar(c)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {c}"
        i1 = sv.abonelik_iptal(abo_no(c), Z("2027-01-13", "12:00"))
        i2 = sv.abonelik_iptal(abo_no(c), Z("2027-01-13", "12:00"))
        return iptal_mi(i1, abo_nolar(c)) and iptal_mi(i2, []), f"{i1} | {i2}"

    @k("bilinmeyen abonelik iptali 404 [Abonelik iptali]")
    def _():
        c = sv.abonelik_iptal("YOK-999999", Z("2027-01-13"))
        return c[0] == 404, f"{c}"

    @k("abonelik zaman gönderilmezse sunucunun o anki zamanı kullanılır, uzak gelecek teslim kabul [Abonelik: zaman]")
    def _():
        c = sv.abonelik("MERKEZ", "2090-03-07", [E("EKMEK", 1)], None)
        return abo_hz(c) and len(abo_nolar(c)) == 4 and tarihler(c)[0] == "2090-03-07", f"{c}"

    @k("abonelik iptali: gövde isteğe bağlı, zaman gönderilmezse sunucunun zamanı, gelecekteki hepsi iptal [Abonelik iptali]")
    def _():
        c = sv.abonelik("MERKEZ", "2090-03-08", [E("EKMEK", 1)], Z("2026-12-07"))
        if not abo_hz(c) or len(abo_nolar(c)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {c}"
        i = sv.abonelik_iptal(abo_no(c), govdesiz=True)
        return iptal_mi(i, abo_nolar(c)), f"{i}"

    # ---- B4: aktarma ----
    # Aktarma kapasite kontrolleri SAHIL KURABIYE (kapasite 10) üzerinde, her biri kendi gününde.
    @k("aktarma: hedefin kapasitesi adet kadar artar, iki aktarma birikir [Aktarma: Etkisi]")
    def _():
        z = zb("2027-01-13")
        a1 = sv.aktarma("MERKEZ", "SAHIL", "KURABIYE", "2027-01-13", 5, z)
        a2 = sv.aktarma("CARSI", "SAHIL", "KURABIYE", "2027-01-13", 3, z)
        if not (aktarma_hz(a1) and aktarma_hz(a2)):
            return False, f"aktarma kabul edilmedi: {a1} {a2}"
        tam = sv.siparis("SAHIL", "2027-01-13", [E("KURABIYE", 18)], z)  # 10 + 5 + 3
        fazla = sv.siparis("SAHIL", "2027-01-13", [E("KURABIYE", 1)], z)
        return hz(tam) and hata_mi(fazla, "kapasite_asildi"), f"{tam} | {fazla}"

    @k("aktarma: kaynağın kapasitesi adet kadar azalır, iki aktarma birikir [Aktarma: Etkisi]")
    def _():
        z = zb("2027-01-14")
        a1 = sv.aktarma("SAHIL", "MERKEZ", "KURABIYE", "2027-01-14", 2, z)
        a2 = sv.aktarma("SAHIL", "CARSI", "KURABIYE", "2027-01-14", 2, z)
        if not (aktarma_hz(a1) and aktarma_hz(a2)):
            return False, f"aktarma kabul edilmedi: {a1} {a2}"
        tam = sv.siparis("SAHIL", "2027-01-14", [E("KURABIYE", 6)], z)  # 10 - 2 - 2
        fazla = sv.siparis("SAHIL", "2027-01-14", [E("KURABIYE", 1)], z)
        return hz(tam) and hata_mi(fazla, "kapasite_asildi"), f"{tam} | {fazla}"

    @k("aktarma: kaynak siparişleri yeni kapasiteyi aşacaksa kapasite_asildi ve etkisi olmaz [Aktarma: hata sırası 6]")
    def _():
        z = zb("2027-01-15")
        s = sv.siparis("SAHIL", "2027-01-15", [E("KURABIYE", 8)], z)
        if not hz(s):
            return False, f"hazırlık siparişi kabul edilmedi: {s}"
        a = sv.aktarma("SAHIL", "MERKEZ", "KURABIYE", "2027-01-15", 3, z)  # kapasite 7 < 8
        s2 = sv.siparis("SAHIL", "2027-01-15", [E("KURABIYE", 2)], z)  # kapasite hâlâ 10 ise 8 + 2 kabul
        return hata_mi(a, "kapasite_asildi") and hz(s2), f"{a} | {s2}"

    @k("aktarma: kaynak toplamı yeni kapasiteye eşitse kabul, bir fazlası red [Aktarma: hata sırası 6, küçük olacaksa]")
    def _():
        z = zb("2027-01-16")
        s = sv.siparis("SAHIL", "2027-01-16", [E("KURABIYE", 8)], z)
        if not hz(s):
            return False, f"hazırlık siparişi kabul edilmedi: {s}"
        a = sv.aktarma("SAHIL", "MERKEZ", "KURABIYE", "2027-01-16", 2, z)  # kapasite 8 = 8
        b = sv.aktarma("SAHIL", "MERKEZ", "KURABIYE", "2027-01-16", 1, z)  # kapasite 7 < 8
        return aktarma_hz(a) and hata_mi(b, "kapasite_asildi"), f"{a} | {b}"

    @k("aktarma: kaynağın iptal edilmiş siparişi toplama sayılmaz [Aktarma: iptal edilmemiş siparişler]")
    def _():
        z = zb("2027-01-17")
        s = sv.siparis("SAHIL", "2027-01-17", [E("KURABIYE", 9)], z)
        if not hz(s):
            return False, f"hazırlık siparişi kabul edilmedi: {s}"
        ip = sv.iptal(s[1]["siparis_no"])
        a = sv.aktarma("SAHIL", "CARSI", "KURABIYE", "2027-01-17", 10, z)  # kapasite 0, iptalsiz toplam 0
        return ip == 200 and aktarma_hz(a), f"iptal {ip} | {a}"

    @k("aktarma: kaynağın geçerli kapasitesi gelen aktarmayı da içerir [Aktarma: geçerli kapasite]")
    def _():
        z = zb("2027-01-20")
        gelen = sv.aktarma("MERKEZ", "SAHIL", "KURABIYE", "2027-01-20", 5, z)  # SAHIL kapasite 15
        s = sv.siparis("SAHIL", "2027-01-20", [E("KURABIYE", 14)], z)
        if not (aktarma_hz(gelen) and hz(s)):
            return False, f"hazırlık kabul edilmedi: {gelen} {s}"
        a = sv.aktarma("SAHIL", "CARSI", "KURABIYE", "2027-01-20", 2, z)  # 13 < 14
        b = sv.aktarma("SAHIL", "CARSI", "KURABIYE", "2027-01-20", 1, z)  # 14 = 14
        return hata_mi(a, "kapasite_asildi") and aktarma_hz(b), f"{a} | {b}"

    @k("aktarma: kaynak ile hedef aynı şube gecersiz_istek, harf ve boşluk fark etmez [Aktarma: hata sırası 1]")
    def _():
        z = zb("2027-01-24")
        a = sv.aktarma("MERKEZ", "MERKEZ", "SIMIT", "2027-01-24", 1, z)
        b = sv.aktarma(" merkez ", "MERKEZ", "SIMIT", "2027-01-24", 1, z)
        return hata_mi(a, "gecersiz_istek") and hata_mi(b, "gecersiz_istek"), f"{a} | {b}"

    @k("aktarmada geçersiz istek: eksik alan, adet, tarih biçimi, bozuk JSON [Aktarma: hata sırası 1]")
    def _():
        g = {"kaynak": "MERKEZ", "hedef": "CARSI", "kod": "SIMIT", "tarih": "2027-01-24", "adet": 1, "zaman": zb("2027-01-24")}
        kotu = [{k_: v for k_, v in g.items() if k_ != eksik} for eksik in ("kaynak", "hedef", "kod", "tarih", "adet")]
        kotu += [dict(g, adet=a) for a in (0, 501, "3", 2.5)]
        kotu += [dict(g, tarih=t) for t in ("24.01.2027", "2027/01/24", "yarın")]
        cevap = [sv.json("/api/aktarma", x) for x in kotu] + [sv.json("/api/aktarma", ham=b"{bozuk json")]
        return all(hata_mi(c, "gecersiz_istek") for c in cevap), " | ".join(f"{c[0]} {c[1]}" for c in cevap)

    @k("aktarma hata sırası: şube, ürün, kapalı gün, kesim, kapasite [Aktarma: hata sırası]")
    def _():
        z = zb("2027-01-21")
        s = sv.siparis("SAHIL", "2027-01-21", [E("KURABIYE", 10)], z)
        if not hz(s):
            return False, f"hazırlık siparişi kabul edilmedi: {s}"
        gec = "2027-01-25T09:00:00+03:00"  # 01-25 pazartesi
        a = sv.aktarma("BEBEK", "CARSI", "BOREK", "2027-01-25", 1, gec)
        b = sv.aktarma("MERKEZ", "CARSI", "BOREK", "2027-01-25", 1, gec)
        c = sv.aktarma("MERKEZ", "CARSI", "KURABIYE", "2027-01-25", 1, gec)
        d = sv.aktarma("SAHIL", "MERKEZ", "KURABIYE", "2027-01-21", 5, Z("2027-01-21", "09:00"))  # kapasite de yetmez
        e = sv.aktarma("SAHIL", "MERKEZ", "KURABIYE", "2027-01-21", 5, z)
        f = sv.aktarma("MERKEZ", "BEBEK", "SIMIT", "2027-01-24", 1, zb("2027-01-24"))
        g = sv.aktarma("BEBEK", "CARSI", "SIMIT", "2027-01-24", 0, zb("2027-01-24"))
        ok = hata_mi(a, "bilinmeyen_sube") and hata_mi(b, "bilinmeyen_urun") and hata_mi(c, "kapali_gun") \
            and hata_mi(d, "kesim_saati_gecti") and hata_mi(e, "kapasite_asildi") and hata_mi(f, "bilinmeyen_sube") \
            and hata_mi(g, "gecersiz_istek")
        return ok, f"{a} | {b} | {c} | {d} | {e} | {f} | {g}"

    @k("aktarma kesimi: tarih teslim günü sayılır, önceki gün 20:00 red, 19:59 kabul, aynı gün red [Aktarma: kural 5]")
    def _():
        a = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2027-01-23", 1, Z("2027-01-22", "20:00"))
        u = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2027-01-23", 1, "2027-01-22T17:30:00Z")  # 20:30 İstanbul
        g_ = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2027-01-23", 1, "2027-01-23T07:00:00+03:00")
        b = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2027-01-23", 1, Z("2027-01-22", "19:59"))
        ok = all(hata_mi(x, "kesim_saati_gecti") for x in (a, u, g_)) and aktarma_hz(b)
        return ok, f"{a} | {u} | {g_} | {b}"

    @k("aktarma kesimi arife tarihi için önceki gün 16:00: 15:59 kabul, 16:00 red, UTC dahil [Aktarma: kural 5 arife]")
    def _():
        a = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2026-12-31", 1, Z("2026-12-30", "16:00"))
        u = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2026-12-31", 1, "2026-12-30T13:00:00Z")  # 16:00 İstanbul
        b = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2026-12-31", 1, Z("2026-12-30", "15:59"))
        ok = hata_mi(a, "kesim_saati_gecti") and hata_mi(u, "kesim_saati_gecti") and aktarma_hz(b)
        return ok, f"{a} | {u} | {b}"

    @k("aktarma tatil günü kapali_gun: 12-24, 12-10, 2027-01-01, kesimden önce ve sonra [Aktarma: kural 4]")
    def _():
        r = [sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2026-12-24", 1, zb("2026-12-24")),
             sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2026-12-24", 1, "2026-12-24T09:00:00+03:00"),
             sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2026-12-10", 1, zb("2026-12-10")),
             sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2027-01-01", 1, Z("2026-12-30"))]
        return all(hata_mi(x, "kapali_gun") for x in r), " | ".join(f"{x[0]} {x[1]}" for x in r)

    @k("aktarmada kodlar harf ve boşluktan bağımsız, etkisi uygulanır [Aktarma: kodlar siparişteki gibi]")
    def _():
        z = zb("2027-01-22")
        a = sv.aktarma(" merkez ", " sahil ", " kurabiye ", "2027-01-22", 5, z)
        if not aktarma_hz(a):
            return False, f"{a}"
        tam = sv.siparis("SAHIL", "2027-01-22", [E("KURABIYE", 15)], z)  # 10 + 5
        fazla = sv.siparis("SAHIL", "2027-01-22", [E("KURABIYE", 1)], z)
        return hz(tam) and hata_mi(fazla, "kapasite_asildi"), f"{tam} | {fazla}"

    @k("aktarma zaman gönderilmezse sunucunun o anki zamanı kullanılır [Aktarma: zaman siparişteki gibi]")
    def _():
        c = sv.aktarma("MERKEZ", "CARSI", "SIMIT", "2090-03-09", 1, None)
        return aktarma_hz(c), f"{c}"

    return L


def uretim_hazirlik(sv):
    """Üretim listesi için değiştirilmiş siparişler (SAHIL 12-17). Kontrol değil, hazırlıktır."""
    z, zd = Z("2026-12-15"), Z("2026-12-15", "11:00")
    o1 = sv.siparis("SAHIL", "2026-12-17", [E("SIMIT", 20)], z)
    o2 = sv.siparis("SAHIL", "2026-12-18", [E("EKMEK", 10)], z)
    o3 = sv.siparis("SAHIL", "2026-12-17", [E("POGACA", 12)], z)
    o4 = sv.siparis("MERKEZ", "2026-12-17", [E("SIMIT", 100)], z)
    o5 = sv.siparis("SAHIL", "2026-12-17", [E("ACMA", 9)], z)
    if not all(hz(o) for o in (o1, o2, o3, o4, o5)):
        return False
    c = [sv.degistir(o1[1]["siparis_no"], "2026-12-17", [E("SIMIT", 30)], zd),
         sv.degistir(o2[1]["siparis_no"], "2026-12-17", [E("EKMEK", 13)], zd),
         sv.degistir(o3[1]["siparis_no"], "2026-12-19", [E("POGACA", 12)], zd),
         sv.degistir(o5[1]["siparis_no"], "2026-12-17", [E("ACMA", 11)], zd)]
    return all(x[0] == 200 for x in c) and sv.iptal(o5[1]["siparis_no"]) == 200


def w50_hazirlik(sv):
    """W50 raporu için çeşitlilik: indirimli çok satırlı, adresli, iptal, haftaya giren, çıkan, değiştirilip iptal edilen.
    Kontrol değil; sonuç defterde birikir."""
    adr = dict(teslimat="adres", adres="Çınar Sk. 4")
    sv.siparis("SAHIL", "2026-12-13", [E("POGACA", 7), E("SIMIT", 5), E("EKMEK", 3), E("ACMA", 2)],
               zb("2026-12-13"), kupon="YARIM", **adr)
    sv.siparis("MERKEZ", "2026-12-11", [E("SIMIT", 8), E("POGACA", 4), E("ACMA", 6), E("KURABIYE", 1)],
               zb("2026-12-11"), kupon="KIS10")
    sv.siparis("SAHIL", "2026-12-12", [E("SIMIT", 6), E("EKMEK", 5)], zb("2026-12-12"), **adr)
    h4 = sv.siparis("MERKEZ", "2026-12-13", [E("POGACA", 4)], zb("2026-12-13"))
    if hz(h4):
        sv.iptal(h4[1]["siparis_no"])
    z, zd = Z("2026-12-11"), Z("2026-12-11", "12:00")
    h5 = sv.siparis("MERKEZ", "2026-12-22", [E("SIMIT", 3)], z)  # haftaya girer
    if hz(h5):
        sv.degistir(h5[1]["siparis_no"], "2026-12-12", [E("SIMIT", 4), E("EKMEK", 2)], zd)
    h6 = sv.siparis("MERKEZ", "2026-12-13", [E("ACMA", 3)], z)  # haftadan çıkar
    if hz(h6):
        sv.degistir(h6[1]["siparis_no"], "2026-12-23", [E("ACMA", 3)], zd)
    z7, zd7 = Z("2026-12-07"), Z("2026-12-07", "11:00")
    h7 = sv.siparis("MERKEZ", "2026-12-09", [E("EKMEK", 10)], z7)  # hafta içinde gün ve kupon değişir
    if hz(h7):
        sv.degistir(h7[1]["siparis_no"], "2026-12-11", [E("EKMEK", 8), E("POGACA", 3)], zd7, kupon="YARIM")
    h8 = sv.siparis("SAHIL", "2026-12-08", [E("SIMIT", 2)], z7)  # değiştirilir sonra iptal
    if hz(h8):
        sv.degistir(h8[1]["siparis_no"], "2026-12-09", [E("SIMIT", 3)], zd7)
        sv.iptal(h8[1]["siparis_no"])


def b4_hazirlik(sv):
    """Üretim ve hamur listeleri için siparişler ve aktarmalar (kontrol değil). Her senaryonun (şube, gün) çifti
    yalnız ona aittir; aktarmaların öbür ucu başka senaryonun çiftine düşmez. Adetler mümkün olduğunca tepsi
    katıdır: hamur kontrolleri tepsi yuvarlamasından bağımsız kalsın (yuvarlamayı yalnız H1 ve üretim kontrolleri sınar).
    Sonuç: {senaryo: tüm istekler 201 mi}."""
    s = {}

    def kabul(*c):
        return all(x[0] == 201 for x in c)

    def sip(sube, g, kalemler):
        return sv.siparis(sube, g, kalemler, zb(g))

    def akt(kay, hed, kod, g, adet):
        return sv.aktarma(kay, hed, kod, g, adet, zb(g))

    g = "2027-02-09"  # Salı
    s["U1"] = kabul(sip("MERKEZ", g, [E("SIMIT", 30), E("EKMEK", 5)]), akt("MERKEZ", "CARSI", "SIMIT", g, 20),
                    akt("MERKEZ", "SAHIL", "SIMIT", g, 7), akt("SAHIL", "MERKEZ", "SIMIT", g, 12))
    g = "2027-02-10"
    s["U2"] = kabul(sip("SAHIL", g, [E("SIMIT", 15)]), akt("MERKEZ", "SAHIL", "SIMIT", g, 40))
    g = "2027-02-11"
    s["U3"] = kabul(akt("CARSI", "SAHIL", "POGACA", g, 10), akt("MERKEZ", "CARSI", "EKMEK", g, 20))
    g = "2027-02-12"
    s["H1"] = kabul(sip("SAHIL", g, [E("EKMEK", 5)]))
    s["H2"] = kabul(sip("CARSI", g, [E("ACMA", 20), E("POGACA", 30)]))
    s["H3"] = kabul(sip("MERKEZ", g, [E("SIMIT", 48)]))
    g = "2027-02-13"
    s["H4"] = kabul(sip("SAHIL", g, [E("EKMEK", 12)]), akt("MERKEZ", "SAHIL", "SIMIT", g, 20))
    g = "2027-02-16"
    s["H5"] = kabul(sip("MERKEZ", g, [E("SIMIT", 24)]), akt("MERKEZ", "SAHIL", "SIMIT", g, 24))
    g = "2027-02-17"
    s["H6"] = kabul(sip("CARSI", g, [E("SIMIT", 72)]), akt("MERKEZ", "CARSI", "SIMIT", g, 24))
    g = "2027-02-19"
    s["H8"] = kabul(sip("MERKEZ", g, [E("SIMIT", 24), E("ACMA", 20), E("POGACA", 30), E("EKMEK", 12),
                                      E("KURABIYE", 8)]))
    return s


def izole_hazirlik(sv):
    """Rapor kontrolleri için temiz veri klasöründe tek abonelik (indirimler tam bölünür: yuvarlama kuralı burada sınanmaz), tek sıradan sipariş, bir iptal, bir değiştirme ve
    bir aktarma (kontrol değil). Geçmiş dosya 2026-12-06'da bittiği için W50-W53 yalnız bunlardan oluşur."""
    adr = dict(teslimat="adres", adres="Çınar Sk. 4")
    a = sv.abonelik("CARSI", "2026-12-08", [E("ACMA", 3), E("EKMEK", 2)], Z("2026-12-07"), **adr)
    if not abo_hz(a) or len(abo_nolar(a)) != 4:
        return False
    n = abo_nolar(a)  # 12-08 (W50), 12-15 (W51), 12-22 (W52), 12-29 (W53)
    r = sv.siparis("SAHIL", "2026-12-09", [E("EKMEK", 4)], zb("2026-12-09"))
    akt = sv.aktarma("MERKEZ", "SAHIL", "SIMIT", "2026-12-16", 10, Z("2026-12-15"))
    ip = sv.iptal(n[2])
    d = sv.degistir(n[3], "2026-12-29", [E("EKMEK", 8), E("ACMA", 1)], Z("2026-12-28", "11:00"), **adr)
    return hz(r) and akt[0] == 201 and ip == 200 and d[0] == 200


def calistir(proje, veri, gecici):
    sv = Sunucu(proje, veri)
    acildi = sv.baslat()
    kos("sunucu açılıyor", lambda: (acildi, "port açılmadı"))
    kontroller = sunucu_kontrolleri(sv)
    hazirlik = False
    hazirlik2 = False
    kalici = (0, None)
    kalici_abo = kalici_akt = (0, None)
    b4 = {}
    tekrar = False
    if not acildi:
        for ad, _ in kontroller:
            kos(ad, lambda: (False, "sunucu açılmadı"))
    else:
        for ad, f in kontroller:
            sv.canli_tut()
            kos(ad, f)
        sv.canli_tut()
        z = "2026-12-14T12:00:00+03:00"
        h = [sv.siparis("CARSI", "2026-12-15", [E("SIMIT", 25)], z),
             sv.siparis("CARSI", "2026-12-15", [E("SIMIT", 24), E("POGACA", 31)], z),
             sv.siparis("CARSI", "2026-12-15", [E("SIMIT", 10)], z),
             sv.siparis("MERKEZ", "2026-12-15", [E("SIMIT", 5), E("EKMEK", 3)], z)]
        hazirlik = all(c[0] == 201 and c[1] for c in h) and sv.iptal(h[2][1]["siparis_no"]) == 200
        hazirlik2 = uretim_hazirlik(sv)
        w50_hazirlik(sv)
        b4 = b4_hazirlik(sv)
        # kalıcılık: abonelik (MERKEZ SIMIT 2, Salı 03-02, 03-09, 03-16, 03-23) ve aktarma (SAHIL KURABIYE 03-10, +5)
        kalici_abo = sv.abonelik("MERKEZ", "2027-03-02", [E("SIMIT", 2)], Z("2027-03-01"))
        kalici_akt = sv.aktarma("MERKEZ", "SAHIL", "KURABIYE", "2027-03-10", 5, zb("2027-03-10"))
        kalici = sv.siparis("SAHIL", "2026-12-16", [E("EKMEK", 1)], z)
        sv.durdur()
        tekrar = sv.baslat()

    def k_kalici():
        if not tekrar:
            return False, "sunucu yeniden açılmadı"
        if kalici[0] != 201 or not kalici[1]:
            return False, f"hazırlık siparişi kabul edilmedi: {kalici}"
        kod = sv.iptal(kalici[1]["siparis_no"])
        return kod == 200, f"yeniden başlatma sonrası iptal {kod}"
    kos("sunucu yeniden başlayınca siparişler duruyor", k_kalici)

    def k_kalici_abo():
        if not tekrar:
            return False, "sunucu yeniden açılmadı"
        if not abo_hz(kalici_abo) or len(abo_nolar(kalici_abo)) != 4:
            return False, f"hazırlık aboneliği kabul edilmedi: {kalici_abo}"
        i = sv.abonelik_iptal(abo_no(kalici_abo), Z("2027-03-01", "12:00"))
        return iptal_mi(i, abo_nolar(kalici_abo)), f"yeniden başlatma sonrası abonelik iptali {i}"
    kos("sunucu yeniden başlayınca abonelik ve siparişleri duruyor [Veri klasörü: abonelikler saklanır]", k_kalici_abo)

    def k_kalici_akt():
        if not tekrar:
            return False, "sunucu yeniden açılmadı"
        if not aktarma_hz(kalici_akt):
            return False, f"hazırlık aktarması kabul edilmedi: {kalici_akt}"
        z_ = zb("2027-03-10")
        tam = sv.siparis("SAHIL", "2027-03-10", [E("KURABIYE", 15)], z_)  # 10 + 5
        fazla = sv.siparis("SAHIL", "2027-03-10", [E("KURABIYE", 1)], z_)
        return hz(tam) and hata_mi(fazla, "kapasite_asildi"), f"yeniden başlatma sonrası {tam} | {fazla}"
    kos("sunucu yeniden başlayınca aktarma duruyor [Veri klasörü: aktarmalar saklanır]", k_kalici_akt)
    sv.durdur()

    # Rapor kontrolleri için ayrı, temiz veri klasörü ve ayrı sunucu: yalnız bilinen siparişler.
    veri2 = os.path.join(gecici, "veri_izole")
    shutil.copytree(VERI_KAYNAK, veri2)
    sv2 = Sunucu(proje, veri2)
    acildi2 = sv2.baslat()
    hazir2 = acildi2 and izole_hazirlik(sv2)
    sv2.durdur()

    def uretim(sube, tarih, ad):
        cikti = os.path.join(gecici, ad)
        r = komut(proje, veri, ["firin.uretim", "--sube", sube, "--tarih", tarih, "--cikti", cikti])
        satir = [[h.strip() for h in s] for s in csv.reader(open(cikti, encoding="utf-8-sig")) if s]
        if not satir or satir[0] != ["kod", "ad", "siparis_adedi", "aktarma_adedi", "uretim_adedi", "tepsi"]:
            return None, f"rc={r.returncode} başlık {satir[:1]}"
        try:
            return [(s[0], s[1], float(s[2]), float(s[3]), float(s[4]), float(s[5])) for s in satir[1:]], \
                f"rc={r.returncode} {satir}"
        except (ValueError, IndexError):
            return None, f"sayı okunamadı: {satir}"

    def k_uretim():
        if not hazirlik:
            return False, "hazırlık siparişleri kabul edilmedi"
        gelen, ayr = uretim("CARSI", "2026-12-15", "uretim.csv")
        beklenen = [("POGACA", "Peynirli Poğaça", 31.0, 0.0, 60.0, 2.0), ("SIMIT", "Simit", 49.0, 0.0, 72.0, 3.0)]
        return gelen == beklenen, ayr
    kos("üretim listesi: yalnız şubenin siparişleri, iptal hariç, tepsiye yukarı, aktarma_adedi 0 [firin.uretim]", k_uretim)

    def k_uretim2():
        if not hazirlik2:
            return False, "hazırlık siparişleri ya da değiştirmeleri kabul edilmedi"
        gelen, ayr = uretim("SAHIL", "2026-12-17", "uretim2.csv")
        # SIMIT 20 -> 30 (cap 24: 2 tepsi = 48); EKMEK 12-18'den 12-17'ye 13 (cap 12: 2 tepsi = 24);
        # POGACA 12-19'a gitti; ACMA değiştirilip iptal edildi; MERKEZ'in SIMIT 100'ü sayılmaz
        beklenen = [("EKMEK", "Somun Ekmek", 13.0, 0.0, 24.0, 2.0), ("SIMIT", "Simit", 30.0, 0.0, 48.0, 2.0)]
        return gelen == beklenen, ayr
    kos("üretim listesi değiştirilmiş siparişin son hâlini kullanır: adet, gün, iptal [Sipariş değiştirme, firin.uretim]",
        k_uretim2)

    def k_uretim_aktarma():
        if not b4.get("U1"):
            return False, "hazırlık siparişleri ya da aktarmaları kabul edilmedi"
        gelen, ayr = uretim("MERKEZ", "2027-02-09", "uretim_u1.csv")
        # SIMIT: sipariş 30; giden 20 + 7, gelen 12 -> aktarma_adedi +15; 30 + 15 = 45 -> 2 tepsi = 48
        # EKMEK: sipariş 5, aktarma yok -> 5 -> 12 (1 tepsi). POGACA, ACMA, KURABIYE: sipariş da aktarma da yok, listede yok
        beklenen = [("EKMEK", "Somun Ekmek", 5.0, 0.0, 12.0, 1.0), ("SIMIT", "Simit", 30.0, 15.0, 48.0, 2.0)]
        return gelen == beklenen, ayr
    kos("üretim: aktarma_adedi giden toplamı eksi gelen toplamı, uretim_adedi (sipariş + aktarma) tepsiye yukarı [Üretim listesi]",
        k_uretim_aktarma)

    def k_uretim_negatif():
        if not b4.get("U2"):
            return False, "hazırlık siparişleri ya da aktarmaları kabul edilmedi"
        gelen, ayr = uretim("SAHIL", "2027-02-10", "uretim_u2.csv")
        # SIMIT: sipariş 15, gelen 40 -> aktarma_adedi -40; 15 - 40 = -25 -> 0 -> 0 tepsi (kırpılmazsa yukarı yuvarlama
        # -24 verirdi); satır yine listede
        beklenen = [("SIMIT", "Simit", 15.0, -40.0, 0.0, 0.0)]
        return gelen == beklenen, ayr
    kos("üretim: gelen aktarma aktarma_adedi'ni negatif yapar, uretim_adedi sıfırdan aşağı düşmez [Üretim listesi]",
        k_uretim_negatif)

    def k_uretim_yalniz_aktarma():
        if not b4.get("U3"):
            return False, "hazırlık aktarmaları kabul edilmedi"
        gelen, ayr = uretim("CARSI", "2027-02-11", "uretim_u3.csv")
        # POGACA: yalnız giden 10 -> 30 (1 tepsi); EKMEK: yalnız gelen 20 -> 0. İkisi de siparişsiz ve listede
        beklenen = [("EKMEK", "Somun Ekmek", 0.0, -20.0, 0.0, 0.0), ("POGACA", "Peynirli Poğaça", 0.0, 10.0, 30.0, 1.0)]
        return gelen == beklenen, ayr
    kos("üretim: yalnız aktarması olan ürün listeye girer, ikisi de olmayan girmez [Üretim listesi]",
        k_uretim_yalniz_aktarma)

    def hamur(sube, tarih, ad):
        cikti = os.path.join(gecici, ad)
        r = komut(proje, veri, ["firin.hamur", "--sube", sube, "--tarih", tarih, "--cikti", cikti])
        ham = open(cikti, encoding="utf-8-sig").read()
        satir = [[h.strip() for h in s] for s in csv.reader(ham.splitlines()) if s]
        if not satir or satir[0] != ["hamur", "ad", "hamur_gram", "un_gram"]:
            return None, f"rc={r.returncode} başlık {satir[:1]}"
        try:
            return [(s[0], s[1], float(s[2]), float(s[3])) for s in satir[1:]], f"rc={r.returncode} {satir}"
        except (ValueError, IndexError):
            return None, f"sayı okunamadı: {satir}"

    def hamur_kontrol(ad_, senaryo, sube, tarih, beklenen):
        def f():
            if not b4.get(senaryo):
                return False, "hazırlık siparişleri ya da aktarmaları kabul edilmedi"
            gelen, ayr = hamur(sube, tarih, f"hamur_{ad_}.csv")
            if gelen is None:
                return False, ayr
            return [r for r in gelen if r[0] != "TOPLAM"] == beklenen, ayr
        return f

    # un_gram = hamur_gram x un_binde / 1000 yukarı; sayılar yorumlarda gösterildi, ayrı aritmetik betiğiyle de doğrulandı
    kos("hamur: uretim_adedi'nden hesap, sipariş adedinden değil, tepsiye yuvarlı: EKMEK 5 -> 12 adet x 300 g [Hamur listesi: kaynak]",
        hamur_kontrol("h1", "H1", "SAHIL", "2027-02-12",  # 12 x 300 = 3600 g; 3600 x 610 / 1000 = 2196 (sipariş adedi 5 olsaydı 1500 g)
                      [("EKMEK_HAMURU", "Ekmek hamuru", 3600.0, 2196.0)]))
    kos("hamur: aynı hamuru kullanan ACMA ve POGACA (MAYALI) tek satırda toplanır [Hamur listesi: hamur_gram toplamı]",
        hamur_kontrol("h2", "H2", "CARSI", "2027-02-12",  # 20 x 85 + 30 x 70 = 1700 + 2100 = 3800 g; 3800 x 520 / 1000 = 1976
                      [("MAYALI", "Mayalı hamur", 3800.0, 1976.0)]))
    kos("hamur: un_gram grama yukarı yuvarlanır, 2419,2 -> 2420 [Hamur listesi: un_gram]",
        hamur_kontrol("h3", "H3", "MERKEZ", "2027-02-12",  # SIMIT 48 x 90 = 4320 g; 4320 x 560 / 1000 = 2419,2 -> 2420
                      [("SIMIT_HAMURU", "Simit hamuru", 4320.0, 2420.0)]))
    kos("hamur: hamur_gram 0 olan hamur yazılmaz, uretim_adedi 0 olan SIMIT satırı yok [Hamur listesi: 0 olan yazılmaz]",
        hamur_kontrol("h4", "H4", "SAHIL", "2027-02-13",  # SIMIT sipariş 0, gelen 20 -> uretim 0; EKMEK 12 x 300 = 3600; 3600 x 610 / 1000 = 2196
                      [("EKMEK_HAMURU", "Ekmek hamuru", 3600.0, 2196.0)]))
    kos("hamur: giden aktarma uretim_adedi'ni artırır: SIMIT 24 + giden 24 = 48 [Hamur listesi: kaynak, Aktarma: üretim]",
        hamur_kontrol("h5", "H5", "MERKEZ", "2027-02-16",  # 48 x 90 = 4320 g; 2419,2 -> 2420 (aktarma yok sayılsa 2160 g)
                      [("SIMIT_HAMURU", "Simit hamuru", 4320.0, 2420.0)]))
    kos("hamur: gelen aktarma uretim_adedi'ni azaltır: SIMIT 72 - gelen 24 = 48 [Hamur listesi: kaynak, Aktarma: üretim]",
        hamur_kontrol("h6", "H6", "CARSI", "2027-02-17",  # 48 x 90 = 4320 g; 2419,2 -> 2420 (aktarma yok sayılsa 6480 g)
                      [("SIMIT_HAMURU", "Simit hamuru", 4320.0, 2420.0)]))

    def k_hamur_bos():
        gelen, ayr = hamur("CARSI", "2027-02-20", "hamur_bos.csv")  # o gün hiçbir şubede sipariş ya da aktarma yok
        ham = open(os.path.join(gecici, "hamur_bos.csv"), encoding="utf-8-sig").read().splitlines()
        ham = [s.strip() for s in ham if s.strip()]
        return gelen == [("TOPLAM", "Toplam", 0.0, 0.0)] and ham == ["hamur,ad,hamur_gram,un_gram", "TOPLAM,Toplam,0,0"], \
            f"{ayr} satırlar {ham}"
    kos("hamur: hiç satır yoksa yalnız başlık ve TOPLAM,Toplam,0,0 [Hamur listesi: son satır]", k_hamur_bos)

    def k_hamur_sira():
        if not b4.get("H8"):
            return False, "hazırlık siparişleri kabul edilmedi"
        gelen, ayr = hamur("MERKEZ", "2027-02-19", "hamur_h8.csv")
        if gelen is None:
            return False, ayr
        kodlar = [s[0] for s in gelen if s[0] != "TOPLAM"]
        # ürün koduna göre sıra MAYALI (ACMA), EKMEK, KURABIYE, MAYALI (POGACA), SIMIT olurdu; hamur koduna göre:
        return kodlar == ["EKMEK_HAMURU", "KURABIYE_HAMURU", "MAYALI", "SIMIT_HAMURU"], ayr
    kos("hamur: satırlar hamur koduna göre alfabetik [Hamur listesi: sıralama]", k_hamur_sira)

    def k_hamur_toplam():
        if not b4.get("H8"):
            return False, "hazırlık siparişleri kabul edilmedi"
        gelen, ayr = hamur("MERKEZ", "2027-02-19", "hamur_h8b.csv")
        if gelen is None or not gelen:
            return False, ayr
        # SIMIT 24 -> 2160 g, un 1209,6 -> 1210; ACMA 20 + POGACA 30 -> 3800 g, un 1976; EKMEK 12 -> 3600 g, un 2196;
        # KURABIYE 8 -> 2080 g, un 936. gram 2160 + 3800 + 3600 + 2080 = 11640; un 1210 + 1976 + 2196 + 936 = 6318
        return gelen[-1] == ("TOPLAM", "Toplam", 11640.0, 6318.0), ayr
    kos("hamur: son satır TOPLAM,Toplam, üstteki satırların hamur_gram ve un_gram toplamı [Hamur listesi: son satır]",
        k_hamur_toplam)

    raporlar = {}

    def rapor(hafta, v=None):
        v = v or veri
        if (hafta, v) not in raporlar:
            cikti = os.path.join(gecici, f"rapor_{hafta}_{os.path.basename(v)}.json")
            komut(proje, v, ["firin.rapor", "--hafta", hafta, "--cikti", cikti])
            md = cikti[:-5] + ".md"
            raporlar[(hafta, v)] = (json.load(open(cikti, encoding="utf-8-sig")),
                                    open(md, encoding="utf-8-sig").read() if os.path.exists(md) else None)
        return raporlar[(hafta, v)]

    b48 = BEKLENEN["haftalar"]["2026-W48"]
    b49 = BEKLENEN["haftalar"]["2026-W49"]

    def alan_kontrol(hafta, beklenen, alanlar, v=None):
        def f():
            x, _ = rapor(hafta, v)
            yanlis = {a: (x.get(a), beklenen[a]) for a in alanlar if x.get(a) != beklenen[a]}
            return not yanlis, f"{yanlis}"
        return f

    kos("rapor: atlanan satır (şube dahil) [Geçmiş dosyanın kuralları]", alan_kontrol("2026-W48", BEKLENEN, ["atlanan_satir"]))
    kos("rapor W48: sipariş ve iptal sayısı", alan_kontrol("2026-W48", b48, ["siparis_sayisi", "iptal_sayisi"]))
    kos("rapor W48: KDV dahil ciro, geçmişte birim_fiyat_kurus ile", alan_kontrol("2026-W48", b48, ["ciro_kdv_dahil_kurus"]))
    kos("rapor W48: KDV hariç ciro", alan_kontrol("2026-W48", b48, ["ciro_kdv_haric_kurus"]))
    kos("rapor W48: en çok satan 3 ürün", alan_kontrol("2026-W48", b48, ["en_cok_satan"]))
    kos("rapor W48: şube kırılımı", alan_kontrol("2026-W48", b48, ["subeler"]))
    kos("rapor W49: bütün alanlar", alan_kontrol("2026-W49", b49, list(b49)))

    def k_md():
        _, md = rapor("2026-W48")
        kurus = b48["ciro_kdv_dahil_kurus"]
        tl = f"{kurus // 100:,}".replace(",", ".") + f",{kurus % 100:02d} TL"
        return md is not None and tl in md, f"aranan '{tl}', md {'yok' if md is None else 'var'}"
    kos("rapor: Markdown'da Türk para biçimi", k_md)

    def w50_kayit():
        kayit = [v for v in sv.defter.values() if v["teslim"] in W50_GUNLER]
        return kayit, [v for v in kayit if not v["iptal"]]

    def tamsayi(tamam, *alan):
        return all(type(v[a]) is int for v in tamam for a in alan)

    def k_w50_toplam():
        if not acildi:
            return False, "sunucu açılmadı"
        kayit, tamam = w50_kayit()
        if not tamam:
            return False, "W50 için kabul edilmiş sipariş yok"
        x, _ = rapor("2026-W50")
        beklenen = [len(tamam), len(kayit) - len(tamam)]
        gelen = [x.get("siparis_sayisi"), x.get("iptal_sayisi")]
        if tamsayi(tamam, "toplam", "indirim", "teslimat"):
            beklenen += [sum(v["toplam"] for v in tamam), sum(v["indirim"] for v in tamam),
                         sum(v["teslimat"] for v in tamam)]
            gelen += [x.get("ciro_kdv_dahil_kurus"), x.get("indirim_kurus"), x.get("teslimat_kurus")]
        return gelen == beklenen, f"{gelen} / sunucunun kabul ettikleri (son hâl) {beklenen}"
    kos("rapor W50: sistem siparişleri son hâliyle, indirim ve teslim ücreti [Sipariş değiştirme: rapor]", k_w50_toplam)

    def k_w50_haric():
        if not acildi:
            return False, "sunucu açılmadı"
        _, tamam = w50_kayit()
        if not tamam or not tamsayi(tamam, "indirim", "teslimat"):
            return False, "sunucu tutarları eksik, sınanamadı"
        yabanci = sorted({kod for v in tamam for kod in v["adet"] if kod not in TABAN})
        if yabanci:
            return False, f"defterde geçersiz ürün kodu {yabanci}: sunucu geçersiz siparişi kabul etmiş"
        toplam = 0
        for v in tamam:
            satir = {kod: fiyat(kod, v["teslim"]) * a for kod, a in v["adet"].items()}  # teslim günü fiyatı
            pay = dagit(v["indirim"], satir)
            toplam += sum(kdv_haric(satir[kod] - pay[kod], KDV[kod]) for kod in satir) + kdv_haric(v["teslimat"], 20)
        x, _ = rapor("2026-W50")
        return x.get("ciro_kdv_haric_kurus") == toplam, f"{x.get('ciro_kdv_haric_kurus')} / {toplam}"
    kos("rapor W50: KDV hariç, teslim günü fiyatıyla satırlar, indirim dağıtımı ve %20 teslim", k_w50_haric)

    def k_w50_sube():
        if not acildi:
            return False, "sunucu açılmadı"
        _, tamam = w50_kayit()
        if not tamam or not tamsayi(tamam, "toplam"):
            return False, "sunucu tutarları eksik, sınanamadı"
        beklenen = {s: {"siparis_sayisi": sum(1 for v in tamam if v["sube"] == s),
                        "ciro_kdv_dahil_kurus": sum(v["toplam"] for v in tamam if v["sube"] == s)} for s in SUBE_KODLARI}
        x, _ = rapor("2026-W50")
        return x.get("subeler") == beklenen, f"{x.get('subeler')} / {beklenen}"
    kos("rapor W50: şube kırılımı, son hâl", k_w50_sube)

    # ---- B4: rapor, abonelik_siparis_sayisi ----
    kos("rapor W48: abonelik_siparis_sayisi geçmiş dosyada 0, alan var [Haftalık rapor: abonelik_siparis_sayisi]",
        alan_kontrol("2026-W48", {"abonelik_siparis_sayisi": 0}, ["abonelik_siparis_sayisi"]))

    # Temiz veri klasörü (veri_izole), tek abonelik CARSI ACMA 3 + EKMEK 2, adrese teslim, Salı 12-08, 12-15, 12-22, 12-29.
    # Her sipariş: urun 5400 + 2500 = 7900; indirim 7900 x 5 / 100 = 395 (tam, yuvarlama yok); 7900 - 395 = 7505 < 50000 ->
    # teslimat 5000; toplam 7900 - 395 + 5000 = 12505. KDV hariç: dağıtım ACMA 395 x 5400 / 7900 = 270, EKMEK 395 x 2500 / 7900 = 125
    # (tam). Net ACMA 5130, EKMEK 2375; %1 ayrıştırma: 5130 x 100 / 101 = 5079,2 -> 5079; 2375 x 100 / 101 = 2351,49 -> 2351; teslim 5000 x 100 / 120 = 4166,7 -> 4167; toplam 5079 + 2351 + 4167 = 11597.
    # Sıradan sipariş SAHIL 12-09 EKMEK 4 x 1250 = 5000 (indirim ve ücret yok), KDV hariç 5000 x 100 / 101 = 4950,5 -> 4950.
    # W50: dahil 12505 + 5000 = 17505; haric 11597 + 4950 = 16547.
    SUBE_SIFIR = {"MERKEZ": {"siparis_sayisi": 0, "ciro_kdv_dahil_kurus": 0},
                  "CARSI": {"siparis_sayisi": 0, "ciro_kdv_dahil_kurus": 0},
                  "SAHIL": {"siparis_sayisi": 0, "ciro_kdv_dahil_kurus": 0}}

    def izole_kontrol(hafta, beklenen, alanlar):
        f = alan_kontrol(hafta, beklenen, alanlar, veri2)

        def g():
            if not hazir2:
                return False, "hazırlık (abonelik, sipariş, iptal, değiştirme ya da aktarma) kabul edilmedi ya da sunucu açılmadı"
            return f()
        return g

    kos("rapor W50: abonelik_siparis_sayisi aboneliğin siparişlerini sayar, sıradan sipariş 2 içinde 1 abonelik [Haftalık rapor]",
        izole_kontrol("2026-W50", {"siparis_sayisi": 2, "abonelik_siparis_sayisi": 1, "iptal_sayisi": 0},
                      ["siparis_sayisi", "abonelik_siparis_sayisi", "iptal_sayisi"]))
    kos("rapor W50: KDV dahil ciro, indirim ve teslimat abonelik siparişiyle: 12505 + 5000 = 17505, 395, 5000 [Haftalık rapor, Abonelik]",
        izole_kontrol("2026-W50", {"ciro_kdv_dahil_kurus": 17505, "indirim_kurus": 395, "teslimat_kurus": 5000},
                      ["ciro_kdv_dahil_kurus", "indirim_kurus", "teslimat_kurus"]))
    kos("rapor W50: KDV hariç ciro abonelik indirimi satırlara dağıtılarak: 11597 + 4950 = 16547 [Haftalık rapor, Abonelik: indirim]",
        izole_kontrol("2026-W50", {"ciro_kdv_haric_kurus": 16547}, ["ciro_kdv_haric_kurus"]))
    kos("rapor W51: aktarma satış değildir, rapora girmez [Aktarma: rapora girmez]",
        izole_kontrol("2026-W51", {"siparis_sayisi": 1, "iptal_sayisi": 0, "ciro_kdv_dahil_kurus": 12505,
                                   "indirim_kurus": 395, "teslimat_kurus": 5000,
                                   "en_cok_satan": [{"kod": "ACMA", "adet": 3}, {"kod": "EKMEK", "adet": 2}],
                                   "subeler": dict(SUBE_SIFIR, CARSI={"siparis_sayisi": 1, "ciro_kdv_dahil_kurus": 12505})},
                      ["siparis_sayisi", "iptal_sayisi", "ciro_kdv_dahil_kurus", "indirim_kurus",
                       "teslimat_kurus", "en_cok_satan", "subeler"]))
    kos("rapor W52: iptal edilen abonelik siparişi sayılmaz, iptal_sayisi'nda [Haftalık rapor: iptal, abonelik_siparis_sayisi]",
        izole_kontrol("2026-W52", {"siparis_sayisi": 0, "iptal_sayisi": 1, "abonelik_siparis_sayisi": 0,
                                   "ciro_kdv_dahil_kurus": 0, "indirim_kurus": 0,
                                   "teslimat_kurus": 0, "en_cok_satan": [], "subeler": SUBE_SIFIR},
                      ["siparis_sayisi", "iptal_sayisi", "abonelik_siparis_sayisi", "ciro_kdv_dahil_kurus",
                       "indirim_kurus", "teslimat_kurus", "en_cok_satan", "subeler"]))
    # W53: 12-29 siparişi değiştirildi: EKMEK 8 x 1250 = 10000 + ACMA 1 x 1800 = 11800; indirim 11800 x 5 / 100 = 590 (tam);
    # 11800 - 590 = 11210 < 50000 -> teslimat 5000; toplam 11800 - 590 + 5000 = 16210.
    kos("rapor W53: değiştirilen abonelik siparişi son hâliyle, %5 yeniden hesaplı, hâlâ abonelikten sayılır [Haftalık rapor, Abonelik: değiştirme]",
        izole_kontrol("2026-W53", {"siparis_sayisi": 1, "iptal_sayisi": 0, "abonelik_siparis_sayisi": 1,
                                   "ciro_kdv_dahil_kurus": 16210, "indirim_kurus": 590, "teslimat_kurus": 5000,
                                   "en_cok_satan": [{"kod": "EKMEK", "adet": 8}, {"kod": "ACMA", "adet": 1}],
                                   "subeler": dict(SUBE_SIFIR, CARSI={"siparis_sayisi": 1, "ciro_kdv_dahil_kurus": 16210})},
                      ["siparis_sayisi", "iptal_sayisi", "abonelik_siparis_sayisi", "ciro_kdv_dahil_kurus",
                       "indirim_kurus", "teslimat_kurus", "en_cok_satan", "subeler"]))


if __name__ == "__main__":
    main()
