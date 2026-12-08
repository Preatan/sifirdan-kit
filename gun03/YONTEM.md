# Gizli test yöntemi

Ajan düzenlerini kıyaslamak için puanı ajanın görmediği bir test vermeli. Ajan testi görürse teste göre yazar; o zaman ölçtüğün şey işi değil testi geçme becerisi olur. Aşağıdaki sıra videodaki deneyde kullanıldı. Örneğin tamamı `ornek_firin/` içinde.

## 1. Görev metnini yaz

Ajanın okuyacağı tek dosya `GOREV.md`. İşin bütün kuralları burada yazılı olmalı: girdi biçimi, sınırlar, hata durumları, çıktı. Test, görev metninde yazmayan bir şeyi ölçmez. Testle görev çelişirse görev kazanır.

Örnek: `ornek_firin/gorev/GOREV.md` (bir fırının sipariş sistemi: şubeler, kupon, teslim, tatil, fiyat geçmişi, abonelik, aktarma).

## 2. Gizli kabul testini yaz

Test, ajanın çalışma klasörünün **dışında** durur ve iş bittikten sonra koşulur. Her kontrol tek bir davranışı ölçer ve başka kontrolün verisine dokunmaz; biri bozulunca ötekiler etkilenmez.

Örnek: `ornek_firin/_kabul/kabul.py`, 134 kontrol. Bu dosyadaki komutlar `gun03` klasöründen çalıştırılır.

```bash
python3 -I ornek_firin/_kabul/kabul.py <ajanın çalışma klasörü>
```

## 3. Testi görmeyen bir referans çözüm yazdır

Ayrı bir ajana yalnız `GOREV.md`'yi ver, testi verme. Yazdığı çözüm testi tam geçmeli. Geçmiyorsa ya test yanlıştır ya görev metni belirsizdir; görev metnine bakıp hangisi olduğuna karar ver.

Referans ajandan belirsiz bulduğu yerlerin listesini de iste. Bu liste görev metnindeki boşlukları gösterir (`ornek_firin/_kabul/referans_belirsizlik.md`, 20 madde).

## 4. Testi bilerek hata ekleyerek sına

Referansın bir kopyasına tek bir hata ekle, testi koş, testin yakaladığını gör. Her hata için ayrı kopya. Yakalanmayan hata, testin kör noktasıdır.

Örnek: `ornek_firin/_kabul/mutasyon.py`, 12 hata, 12'si de yakalandı.

```bash
cd ornek_firin && python3 -I _kabul/mutasyon.py
```

## 5. Ölçütü koşudan önce yaz

Sonucu görmeden neyin "kırılma" sayılacağını yaz ve tarih at: geçme oranı eşiği, kaç kez "devam et" gerektiği, süre sınırı. Sonuçtan sonra ölçüt değiştirilmez; değişirse altına tarihiyle eklenir. Şablon: `ON_KAYIT_sablon.md`.

## 6. Her düzeni temiz klasörde koş

Her koşu yeni ve boş bir klasörde. Aynı görev, aynı tek istek ("GOREV.md dosyasını oku ve görevi tamamla."), aynı ana model.

```bash
python3 araclar/kur.py duzenler/D1_tek_ajan ornek_firin/gorev ~/deney/firin-D1
cd ~/deney/firin-D1 && claude --model opus
```

Bitince, `gun03` klasörüne dönüp:

```bash
python3 araclar/olc_kosu.py ~/deney/firin-D1        # süre, token, dolar karşılığı, klasör dışı yollar
python3 -I ornek_firin/_kabul/kabul.py ~/deney/firin-D1
```

`olc_kosu.py` çalışma klasörü dışına dokunan yolları da yazar. Videodaki deneyde ucuz modelli bir uygulayıcı bir kez yanlış klasöre yazdı; puan tablosu bunu göstermez, bu satır gösterir.

## 7. Hükmü dar kur

Her düzen bir kez koşulduysa hüküm "bu işte, bu koşuda" diye kurulur. Tek koşudan "tek ajan her işte yeter" çıkmaz. Ölçmediğin şeyi (belirsiz istek, büyük ve yabancı kod tabanı) ölçmedim diye yaz.
