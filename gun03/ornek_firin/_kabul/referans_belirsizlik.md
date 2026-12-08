# B4 referans çözümünün belirsizlik listesi

Kaynak: testi görmeyen referans ajanın teslim raporu, 07.12.2026 10:37 UTC, oturum kaydından birebir. Maddelerin bir kısmı `referans/firin/` içinde `KARAR` yorumuyla işaretli (16 satır).

**Belirsizlik listesi** (kodda `KARAR` yorumlu)
1. Aynı ürün ve aynı gün için iki fiyat değişikliği satırı varsa dosyada sonraki kazanır.
2. `zaman` null ya da yok ise sunucu saati kullanılır. Saat dilimsiz zaman İstanbul sayılır. Çözülemeyen zaman (tarih-only dahil) `gecersiz_istek` olur.
3. Telefon karşılaştırması yalnız rakamlarla yapılır (tek kullanımlık kupon için).
4. Boş ya da boşluktan oluşan `musteri`, `telefon`, `sube` ve `adres` eksik sayılır.
5. `adet` yalnız JSON tam sayısı olabilir; `3.0` ve `true` geçersiz.
6. `teslimat: null` "magaza" sayılır; harf büyüklüğü duyarlı (`"Adres"` geçersiz).
7. Boş kupon `""` "kupon yok" sayılır. Metin olmayan kupon `gecersiz_istek`. Abonelikte ve abonelik siparişi değiştirmede boş ya da null kupon "gönderilmedi" sayılır.
8. Tekil iptalde kesim denetimi yok. Zaten iptal edilmiş siparişi tekrar iptal etmek 200 döner.
9. `kapasite.csv`'de satırı olmayan şube/ürün kapasitesi 0 sayılır.
10. Aktarmada pasif ürün `bilinmeyen_urun` olur; kaynak=hedef denetimi normalize koda göre yapılır.
11. Abonelik iptalinde gövde yoksa `{}` sayılır. Gövde nesne değilse ya da `zaman` çözülemezse `gecersiz_istek` olur.
12. Geçmiş dosya: tekrar anahtarı (siparis_no, ürün kodu) yalnız geçerli satırlardan kurulur. Şube, tarih ve durum siparişin ilk geçerli satırından alınır. Aynı siparişin satırları farklı durumdaysa bunlara bakılmaz.
13. `?tarih` çözülemezse `/api/urunler` 400 `gecersiz_istek` döner.
14. HTTP kodları: `gecersiz_istek` 400, bilinmeyen şube/ürün, `kapali_gun`, `kesim_saati_gecti`, `gecersiz_kupon` 422, `kapasite_asildi` 409.
15. Sipariş ve abonelik numaraları `S-000001` ve `A-000001` biçimindedir. Bilinmeyen yol 404 `{"hata":"bulunamadi"}`.
16. Rapor hafta metni geçersizse (`YYYY-Www` değil) CLI hata verir.
17. Kuruş payı dağıtımında kalan kuruş, tutarı en büyük satırdan başlayarak birer birer eklenir (şartnamedeki gibi).
18. Abonelik kapasite ve kesim denetimi: tüm günler denetlenir, biri tutmazsa hiçbir sipariş kaydedilmez.
19. Üretim ve hamur CLI'ında bilinmeyen şube çıkış kodu 2 ile hata verir.
20. Hamur: reçetesi ya da hamur tanımı olmayan ürün listeye girmez.
