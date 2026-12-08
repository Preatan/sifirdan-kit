"""Sipariş sunucusu: python3 -m firin.sunucu --port 8765"""
import argparse
import html
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

from . import siparis as sp
from .depo import Depo
from .ortak import Katalog, simdi, tarih_coz, tl

KILIT = threading.Lock()

SAYFA = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sabah Fırını - Sipariş</title>
<style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:2rem auto;padding:0 1rem;color:#2b2118}
label{display:block;margin:.6rem 0 .2rem}
input,select,textarea{font:inherit;padding:.3rem;width:100%%;box-sizing:border-box}
li{margin:.4rem 0}li input{width:5rem}
button{margin-top:1rem;padding:.6rem 1.2rem;font:inherit}
#sonuc{margin-top:1rem;font-weight:bold}
</style>
</head>
<body>
<h1>Sabah Fırını</h1>
<p>Ertesi gün için sipariş verin. Pazartesi günleri fırın kapalıdır.</p>
<h2>Ürünler</h2>
<form id="siparis-formu" action="/api/siparis" method="post">
<ul id="urunler">
%(urunler)s
</ul>
<label for="sube">Şube</label>
<select id="sube" name="sube" required>
%(subeler)s
</select>
<label for="teslim_tarihi">Teslim tarihi</label>
<input type="date" id="teslim_tarihi" name="teslim_tarihi" required>
<label for="musteri">Adınız</label>
<input id="musteri" name="musteri" required>
<label for="telefon">Telefon</label>
<input id="telefon" name="telefon" required>
<label for="kupon">Kupon kodu</label>
<input id="kupon" name="kupon">
<fieldset>
<legend>Teslimat</legend>
<label><input type="radio" name="teslimat" value="magaza" checked> Mağazadan alma</label>
<label><input type="radio" name="teslimat" value="adres"> Adrese teslim</label>
</fieldset>
<label for="adres">Adres (adrese teslimde)</label>
<textarea id="adres" name="adres"></textarea>
<button type="submit">Siparişi ver</button>
</form>
<div id="sonuc"></div>
<script>
document.getElementById('siparis-formu').addEventListener('submit', function (e) {
  e.preventDefault();
  var f = e.target, kalemler = [];
  document.querySelectorAll('input[data-kod]').forEach(function (i) {
    var a = parseInt(i.value, 10);
    if (a > 0) kalemler.push({kod: i.getAttribute('data-kod'), adet: a});
  });
  var govde = {musteri: f.musteri.value, telefon: f.telefon.value, sube: f.sube.value,
    teslim_tarihi: f.teslim_tarihi.value, kalemler: kalemler,
    teslimat: f.teslimat.value};
  if (f.kupon.value.trim()) govde.kupon = f.kupon.value;
  if (f.teslimat.value === 'adres') govde.adres = f.adres.value;
  fetch('/api/siparis', {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(govde)}).then(function (r) { return r.json(); }).then(function (j) {
    document.getElementById('sonuc').textContent = j.hata ? ('Hata: ' + j.hata) :
      ('Siparişiniz alındı: ' + j.siparis_no + ', toplam ' + (j.toplam_kurus / 100).toFixed(2) + ' TL');
  });
});
</script>
</body>
</html>
"""


def sayfa_html(kat):
    bugun = simdi().date()
    urunler = []
    for u in kat.urunler.values():
        if not u["aktif"]:
            continue
        f = kat.fiyat(u["kod"], bugun)
        urunler.append(
            '<li><span class="ad">%s</span> <span class="fiyat" data-fiyat-kurus="%d">%s</span> '
            '<input type="number" min="0" max="500" value="0" data-kod="%s" aria-label="%s adet"></li>'
            % (html.escape(u["ad"]), f, tl(f), html.escape(u["kod"]), html.escape(u["ad"]))
        )
    subeler = ['<option value="%s">%s</option>' % (html.escape(k), html.escape(ad)) for k, ad in kat.subeler.items()]
    return (SAYFA % {"urunler": "\n".join(urunler), "subeler": "\n".join(subeler)}).encode("utf-8")


def json_coz(ham):
    try:
        return json.loads(ham.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise sp.Hata("gecersiz_istek")


class Isleyici(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _gonder(self, kod, veri, tur="application/json; charset=utf-8"):
        if not isinstance(veri, bytes):
            veri = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def _govde(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n > 0 else b""

    def _yol(self):
        p = urlsplit(self.path)
        yol = p.path
        if len(yol) > 1:
            yol = yol.rstrip("/")
        return yol, parse_qs(p.query)

    def do_GET(self):
        yol, q = self._yol()
        try:
            with KILIT:
                kat = Katalog()
                if yol == "/":
                    return self._gonder(200, sayfa_html(kat), "text/html; charset=utf-8")
                if yol == "/api/urunler":
                    # KARAR: çözülemeyen ?tarih = 400 gecersiz_istek.
                    if "tarih" in q:
                        gun = tarih_coz(q["tarih"][0])
                        if gun is None:
                            raise sp.Hata("gecersiz_istek")
                    else:
                        gun = simdi().date()
                    return self._gonder(200, [
                        {"kod": u["kod"], "ad": u["ad"], "fiyat_kurus": kat.fiyat(u["kod"], gun), "kdv_orani": u["kdv"]}
                        for u in kat.urunler.values() if u["aktif"]
                    ])
                if yol == "/api/subeler":
                    return self._gonder(200, [{"kod": k, "ad": ad} for k, ad in kat.subeler.items()])
            self._bulunamadi()
        except sp.Hata as h:
            self._gonder(h.http, {"hata": h.kod})

    def _bulunamadi(self):
        self._gonder(404, {"hata": "bulunamadi"})

    def do_POST(self):
        yol, _ = self._yol()
        ham = self._govde()
        try:
            self._post(yol, ham)
        except sp.Hata as h:
            self._gonder(h.http, {"hata": h.kod})

    def _post(self, yol, ham):
        m = re.fullmatch(r"/api/(siparis|abonelik)/([^/]+)/(iptal|degistir)", yol)
        with KILIT:
            kat = Katalog()
            depo = Depo()
            if yol == "/api/siparis":
                return self._gonder(201, sp.siparis_olustur(kat, depo, json_coz(ham)))
            if yol == "/api/abonelik":
                return self._gonder(201, sp.abonelik_olustur(kat, depo, json_coz(ham)))
            if yol == "/api/aktarma":
                return self._gonder(201, sp.aktarma_olustur(kat, depo, json_coz(ham)))
            if m and m.group(1) == "siparis" and m.group(3) == "iptal":
                return self._gonder(200, sp.siparis_iptal(depo, unquote(m.group(2))))
            if m and m.group(1) == "siparis" and m.group(3) == "degistir":
                no = unquote(m.group(2))
                if depo.siparis(no) is None:
                    raise sp.Hata("bulunamadi")
                return self._gonder(200, sp.siparis_degistir(kat, depo, no, json_coz(ham)))
            if m and m.group(1) == "abonelik" and m.group(3) == "iptal":
                no = unquote(m.group(2))
                if depo.abonelik(no) is None:
                    raise sp.Hata("bulunamadi")
                govde = json_coz(ham) if ham.strip() else None
                return self._gonder(200, sp.abonelik_iptal(kat, depo, no, govde))
        self._bulunamadi()


def main():
    ap = argparse.ArgumentParser(description="Sabah Fırını sipariş sunucusu")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    ThreadingHTTPServer.allow_reuse_address = True
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Isleyici)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
