"""Sistemin aldığı sipariş, abonelik ve aktarmaların kalıcı deposu (veri klasöründe sistem.json)."""
import json
import os

from .ortak import veri_dizini

DOSYA = "sistem.json"


def _bos():
    return {
        "siparisler": [],
        "abonelikler": [],
        "aktarmalar": [],
        "sayac": {"siparis": 0, "abonelik": 0, "aktarma": 0},
    }


class Depo:
    def __init__(self):
        self.yol = os.path.join(veri_dizini(), DOSYA)
        self.d = _bos()
        if os.path.exists(self.yol):
            with open(self.yol, encoding="utf-8") as f:
                self.d = json.load(f)

    @property
    def siparisler(self):
        return self.d["siparisler"]

    @property
    def abonelikler(self):
        return self.d["abonelikler"]

    @property
    def aktarmalar(self):
        return self.d["aktarmalar"]

    def sonraki(self, tur, onek):
        self.d["sayac"][tur] += 1
        return "%s-%06d" % (onek, self.d["sayac"][tur])

    def siparis(self, no):
        for s in self.siparisler:
            if s["no"] == no:
                return s
        return None

    def abonelik(self, no):
        for a in self.abonelikler:
            if a["no"] == no:
                return a
        return None

    def kaydet(self):
        gecici = self.yol + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(self.d, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(gecici, self.yol)
