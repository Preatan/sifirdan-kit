# Gün 3 · Tek ajan mı, ekip mi?

Videoda aynı işi (bir fırının sipariş sistemi) beş ajan düzeniyle yaptırdım ve puanı ajanların görmediği 134 kontrollük bir testle verdim. Bu klasör o deneyin yöntemi, rol dosyaları ve tekrar koşmak için gereken her şey.

## Sonuç (en büyük basamak, her düzen bir kez)

| Düzen | Ne | Gizli test | Süre | Dolar (API karşılığı) |
|---|---|---|---|---|
| D1 | Tek ajan | 134/134 | 7 dk 8 sn | 2,11 |
| D2 | Planlayıcı + ana ajan uygular | 134/134 | 9 dk 28 sn | 2,86 |
| D3 | Planlayıcı + ana ajan + inceleyici | 134/134 | 14 dk 4 sn | 4,37 |
| D4 | Yönetici + 4 paralel uygulayıcı + inceleyici | 134/134 | 13 dk 28 sn | 5,86 |
| D5 | D4, uygulayıcılar ucuz modelde | 134/134 | 15 dk 15 sn | 5,48 |

Ana model hepsinde Opus 5.5. Dolar rakamları API liste fiyatı karşılığıdır, abonelik ücreti değil. Tek koşu: hüküm "bu işte, bu koşuda".

Basamak: işi dört adımda büyüttüm (B1 26 kontrol, B4 134 kontrol). Kitteki örnek iş en büyük basamaktır (B4); B1-B3 adları videodaki deneyden gelir, kitte ayrı klasörleri yok.

Süre, koşuyu başlatan betiğin saatiyle ölçüldü. `olc_kosu.py` süreyi oturum kayıtlarındaki ilk ve son zaman damgasından okur, birkaç saniye farklı çıkabilir.

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `YONTEM.md` | Gizli test yöntemi adım adım: görev, gizli test, testi görmeyen referans, bilerek hata ekleme, ön kayıt, koşu |
| `KARAR.md` | Ekibi ne zaman kurarım: deneyden çıkan sıra |
| `ON_KAYIT_sablon.md` | Ölçütü koşudan önce yazmak için boş şablon |
| `roller/` | `planlayici.md`, `uygulayici.md`, `inceleyici.md`: videoda koşan alt ajan rol dosyaları |
| `duzenler/` | Beş düzenin ayarı (`settings.json`), hangi rolleri kullandığı (`roller.txt`) ve D2-D5'te talimatı (`CLAUDE.md`). D1'de talimat dosyası yok: tek ajan yalnız görevi okur |
| `araclar/kur.py` | Bir düzen için temiz çalışma klasörü kurar (görev + talimat + roller; gizli testi kopyalamaz, görev klasöründe `_kabul` ya da `kabul.py` görürse durur) |
| `araclar/olc_kosu.py` | Koşunun süresi, token'ı, dolar karşılığı ve klasör dışına dokunan yollar. Yalnız yerelde okur |
| `ornek_firin/gorev/` | Ajana verilen görev ve veri |
| `ornek_firin/_kabul/` | Gizli test (`kabul.py`), testi görmeyen referans çözüm, belirsizlik listesi, bilerek hata ekleme (`mutasyon.py`). **Ajana verilmez** |

## Deneyi tekrar koşmak

Gerekenler: Claude Code, Python 3.9 ve üzeri (ek paket yok). macOS ve Linux'ta yazıldı. Komutlar kit deposunun kökünden:

```bash
cd gun03
python3 araclar/kur.py duzenler/D3_inceleyici ornek_firin/gorev ~/deney/firin-D3
cd ~/deney/firin-D3 && claude --model opus
# istek: GOREV.md dosyasını oku ve görevi tamamla.
```

Ajan bitince, `gun03` klasöründen:

```bash
python3 araclar/olc_kosu.py ~/deney/firin-D3
python3 -I ornek_firin/_kabul/kabul.py ~/deney/firin-D3
```

Videodaki koşular böyle yapıldı: her koşu yeni ve boş bir klasörde (adı yalnız `-` ya da `_` ile ayrılan iki klasör, örneğin `firin_D3` ve `firin-D3`, aynı kayıt dizinine düşer; adları harf ya da rakamla ayır), ayrı bir ayar dizininde (`CLAUDE_CONFIG_DIR`, kendi kural dosyalarım ve hafızam yüklenmesin diye), izin kipi auto mode. Ajan hiç onay beklemeden çalıştı. Kendi koşunda ayrı ayar dizini kullanırsan `olc_kosu.py`'yi aynı `CLAUDE_CONFIG_DIR` ile çalıştır, kayıtları oradan okur.

Kendi işin için: `YONTEM.md`'deki sırayla kendi görevini ve gizli testini yaz, `ornek_firin/` yerine onu kullan.

## Notlar

- `settings.json` içindeki `disableAllHooks`, kendi kancalarının koşuyu etkilememesi içindir. D1 ayrıca alt ajanı kapatır.
- Rol dosyalarında model `opus` yazılı. D5'te `roller.txt` içindeki `uygulayici:sonnet` satırı, kurulumda uygulayıcının modelini `sonnet` yapar. Hesabında hangi modellere erişim varsa ona göre değiştir.
- `olc_kosu.py` içindeki fiyat tablosu videodaki hesapta kullanılan değerlerdir. Güncel fiyatı kontrol et.
- Önbelleğe yazma iki fiyatlıdır: 5 dakikalık yazma girişin 1,25 katı, 1 saatlik yazma 2 katı. Videodaki dokuz koşunun hepsinde ana oturum yalnız 1 saatlik katmana, alt ajanlar yalnız 5 dakikalık katmana yazdı. Hepsini 5 dakika fiyatıyla sayan hesap faturayı düşük gösterir; videonun ilk hesabında bu hata vardı ve düzeltildi. `olc_kosu.py` katmanı kayıttan okur, okuyamazsa toplamı "—" yazar.
- `olc_kosu.py`'nin klasör dışı yol listesi yalnız araç girdilerindeki mutlak yolları görür; "yok" sonucu kanıt değil, ipucudur.
- Demo işi ve verisi uydurmadır. Testteki telefon numaraları da gerçek değildir.
