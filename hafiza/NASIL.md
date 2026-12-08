# Hafıza nasıl kurulur

Model her oturuma sıfırdan başlar. Hafıza, ona dünü okutan küçük bir dosya düzenidir.

## Üç katman

| Katman | Ne tutar | Örnek |
|---|---|---|
| `genel/` | Her projede işe yarayan bilgi | yazım kuralı, kullandığın araç tercihleri |
| `proje/` | Yalnız bu projeye ait karar ve durum | veri kaynağı, açık işler |
| `musteri/` | Bir müşteri ya da paydaşın tercihi | rapor biçimi, iletişim kuralı |

## Karar sorusu

Yeni bir bilgiyi kaydederken tek soru sor: **"Bu bilgi başka bir projede de işe yarar mı?"**

- Evet: `genel/`
- Hayır: `proje/`
- Bir kişiye ya da müşteriye ait tercih: `musteri/`
- İkisi birden ise genel kısmı `genel/` altına, kişiye özel kısmı `musteri/` altına yaz.

## İndeks kuralı

- Her katmanın `INDEKS.md` dosyası var. Her kayıt **tek satır**, en çok ~150 karakter.
- Ayrıntı ayrı dosyaya gider, indeks satırı ona bağlanır.
- İndekse ayrıntı yazma. İndeks uzadıkça model onu okurken bağlamı şişirir.
- Yeni kayıt ekleyince ilgili `INDEKS.md` dosyasına bir satır ekle, eskiyen kaydı sil ya da düzelt.
- Haftada bir `python3 olc.py --hafiza hafiza` çalıştır: kırık bağlantı, uzun satır ve indekse girmemiş kayıt sayısını verir.

## Ne zaman yazılır

- Kullanıcı modeli düzelttiğinde, oturumun sonunu beklemeden. Düzeltme unutulursa aynı hata yarın tekrar eder.
- Bir karar verildiğinde, nedeniyle birlikte.
- Geçici bir istek ("bu seferlik kısa yaz") kalıcı kural değildir, yazılmaz.

## Modele indeksi önce okut

İşe başlarken model önce indeksleri okur, yalnız ilgili kaydı açar. Bunu `AGENTS.md` içine yazarsan her oturumda, hangi araçla açarsan aç, kendiliğinden olur.

## AGENTS.md'ye eklenecek satırlar

```
## Hafıza
- İşe başlamadan önce hafiza/genel/INDEKS.md ve hafiza/proje/INDEKS.md dosyalarını oku, yalnız ilgili kaydı aç.
- Müşteriyle ilgili işte hafiza/musteri/INDEKS.md dosyasını da oku.
- Yeni bilgi kaydederken hafiza/NASIL.md içindeki karar sorusunu uygula, ilgili INDEKS.md dosyasına tek satır ekle.
- Eskimiş ya da yanlış çıkan kaydı sil, üstüne yazma.
```

## Doğrulama

Yeni bir oturum aç ve sor: "Dün nerede kaldık?" Model `devir_notu.md` ve indeksten doğru cevabı veriyorsa düzen çalışıyor demektir. Vermiyorsa indeks eksik ya da talimat AGENTS.md içinde yok. Aynı soruyu kullandığın ikinci araçta da sor: hafıza dosyalarda olduğu için cevap aynı gelmeli.
