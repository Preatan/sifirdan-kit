"""Bir düzen için boş çalışma klasörü kurar: görev dosyaları + düzenin CLAUDE.md'si + .claude/settings.json + rol dosyaları.

    python3 araclar/kur.py duzenler/D3_inceleyici ornek_firin/gorev ~/deney/firin-D3

Hedef klasör var olmamalı. Gizli test (ornek_firin/_kabul) KOPYALANMAZ: ajan onu görmemeli.
roller.txt satırı "uygulayici:sonnet" ise rol dosyasındaki model satırı o modelle değiştirilir.
"""
import os
import re
import shutil
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def kur(duzen, gorev, hedef):
    duzen, gorev, hedef = (os.path.abspath(os.path.expanduser(x)) for x in (duzen, gorev, hedef))
    if os.path.exists(hedef):
        sys.exit(f"hedef zaten var: {hedef}")
    for dosya in ("settings.json", "roller.txt"):
        if not os.path.isfile(os.path.join(duzen, dosya)):
            sys.exit(f"düzen klasöründe {dosya} yok: {duzen}")
    for kok, klasorler, dosyalar in os.walk(gorev):
        if os.path.basename(kok) == "_kabul" or "_kabul" in klasorler or "kabul.py" in dosyalar:
            sys.exit("görev klasörü gizli testi içeriyor; ajana yalnız görev verilir: " + kok)
    roller = open(os.path.join(duzen, "roller.txt"), encoding="utf-8").read().split()
    for satir in roller:
        if not os.path.isfile(os.path.join(KIT, "roller", satir.partition(":")[0] + ".md")):
            sys.exit(f"rol dosyası yok: {satir}")
    shutil.copytree(gorev, hedef)
    if os.path.exists(os.path.join(duzen, "CLAUDE.md")):
        shutil.copy(os.path.join(duzen, "CLAUDE.md"), os.path.join(hedef, "CLAUDE.md"))
    ajanlar = os.path.join(hedef, ".claude", "agents")
    os.makedirs(ajanlar)
    shutil.copy(os.path.join(duzen, "settings.json"), os.path.join(hedef, ".claude", "settings.json"))
    for satir in roller:
        rol, _, model = satir.partition(":")
        metin = open(os.path.join(KIT, "roller", rol + ".md"), encoding="utf-8").read()
        if model:
            metin, n = re.subn(r"(?m)^model: .*$", "model: " + model, metin, count=1)
            if n != 1:
                sys.exit(f"{rol}.md içinde model satırı yok")
        open(os.path.join(ajanlar, rol + ".md"), "w", encoding="utf-8").write(metin)
    print("kuruldu:", hedef)
    for kok, _, dosyalar in sorted(os.walk(hedef)):
        if os.path.relpath(kok, hedef).split(os.sep)[0] == "veri":
            continue
        for d in sorted(dosyalar):
            print("  ", os.path.relpath(os.path.join(kok, d), hedef))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    kur(*sys.argv[1:])
