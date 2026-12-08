# Görev: Sabah Fırını sipariş sistemi

Müşterimiz Sabah Fırını, üç şubeli bir mahalle fırını (uydurma işletme). Bugüne kadar siparişleri telefonla ve bir tabloyla aldılar. Bizden istedikleri: müşterinin ertesi gün için sipariş verdiği bir sayfa, her şubede fırıncıya sabah ne kadar üreteceğini söyleyen liste ve sahibine haftalık rapor. Kampanya için kupon kullanmak ve adrese teslim etmek istiyorlar. Tatil günlerini, fiyat değişikliklerini ve müşterinin siparişini değiştirmesini de sistem yönetmeli. Son olarak: düzenli müşteriler için haftalık abonelik, bir şubenin başka şube için üretmesi (aktarma) ve fırıncıya sabah ne kadar hamur ve un hazırlayacağını söyleyen liste.

Bu klasörde çalışan bir Python projesi teslim et. Python 3.9 ve üstünde çalışmalı, **yalnız standart kütüphane** kullanılmalı (dış paket yok). Kod `firin` adlı paketin içinde olmalı, komutlar bu klasörden çalıştırılır.

## Veri klasörü

Sistem verisini `FIRIN_VERI` ortam değişkenindeki klasörde tutar. Değişken yoksa `./veri` kullanılır. Bu klasörde şu dosyalar hazır gelir:

- `urunler.csv`: `kod, ad, fiyat_kurus, kdv_orani, tepsi_kapasitesi, aktif`. Fiyat KDV dahil, kuruş cinsinden tam sayı. `kdv_orani` yüzde. `aktif` 1 ise satışta, 0 ise değil.
- `subeler.csv`: `kod, ad`. Üç şube.
- `kapasite.csv`: `sube, kod, gunluk_kapasite`. Her şubenin her ürün için günlük kapasitesi.
- `kuponlar.csv`: `kod, tur, deger, min_kurus, son_tarih, tek_kullanim`. Kuralları aşağıda.
- `tatiller.csv`: `tarih, tur, ad`. `tur` `tatil` ya da `arife`.
- `fiyat_degisiklikleri.csv`: `kod, gecerlilik_tarihi, fiyat_kurus`. Kuralları aşağıda.
- `receteler.csv`: `kod, hamur, hamur_gram`. Her ürünün bir adedi için gereken hamur türü ve gramı.
- `hamurlar.csv`: `hamur, ad, un_binde`. Her hamur türünün bin gramındaki un gramı.
- `gecmis_siparisler.csv`: eski tablodan aktarılmış Kasım ve Aralık başı siparişleri. Sütunlar: `siparis_no, sube, teslim_tarihi, kod, adet, birim_fiyat_kurus, durum`. **Bu dosya temiz değil**, kuralları aşağıda. Eski sistemde kupon ve adrese teslim yoktu.

Sistemin aldığı yeni siparişleri, abonelikleri ve aktarmaları nasıl saklayacağın senin seçimin, ama aynı veri klasöründe durmalı ve sunucu yeniden başlatılınca kaybolmamalı.

Tüm tutarlar kuruş cinsinden tam sayıdır. "Yarım yukarı yuvarlama": kesirli kuruş 0,5 ve üstüyse yukarı, altındaysa aşağı.

## 1. Sipariş sunucusu

`python3 -m firin.sunucu --port 8765` ile başlar, `127.0.0.1` üzerinde dinler.

- `GET /`: müşterinin sipariş sayfası. Türkçe HTML. Satıştaki ürünleri adı ve fiyatıyla listeler, şube seçimi, kupon alanı, mağazadan alma ya da adrese teslim seçimi içeren bir sipariş formu vardır ve formu `/api/siparis`'e gönderir. Ürün adları, fiyatlar ve şube adları sayfaya sunucuda yazılır: sayfa JavaScript çalışmadan da bunları gösterir.
- `GET /api/urunler`: `200`, JSON liste. Yalnız `aktif` ürünler. Her öğe: `{"kod", "ad", "fiyat_kurus", "kdv_orani"}`. `fiyat_kurus` bugünün (İstanbul) fiyatıdır; `?tarih=YYYY-MM-DD` verilirse o günün fiyatı.
- `GET /api/subeler`: `200`, JSON liste. Her öğe: `{"kod", "ad"}`.
- `POST /api/siparis`: gövde JSON:
  ```json
  {"musteri": "Ayşe Y.", "telefon": "05xx", "sube": "CARSI", "teslim_tarihi": "2026-12-10",
   "kalemler": [{"kod": "SIMIT", "adet": 10}], "zaman": "2026-12-09T18:45:00+03:00",
   "kupon": "KIS10", "teslimat": "adres", "adres": "Çınar Sk. 4"}
  ```
  - `zaman`: siparişin verildiği an (ISO 8601, saat dilimi bilgisiyle: `+03:00` gibi bir fark ya da UTC için `Z`). Gönderilmezse sunucunun o anki zamanı kullanılır.
  - `kupon`: isteğe bağlı.
  - `teslimat`: isteğe bağlı, `"magaza"` (varsayılan) ya da `"adres"`. `"adres"` ise `adres` alanı boş olmayan bir metin olmalı.
  - Başarılı: `201`,
    ```json
    {"siparis_no": "<metin>", "urun_kurus": 0, "indirim_kurus": 0, "teslimat_kurus": 0, "toplam_kurus": 0}
    ```
    `urun_kurus` = KDV dahil fiyat × adet toplamı. Fiyat, **teslim tarihinde geçerli** fiyattır (aşağıda). `toplam_kurus` = `urun_kurus - indirim_kurus + teslimat_kurus`.
  - Hata: `4xx` durum kodu ve `{"hata": "<kod>"}`.
- `POST /api/siparis/<siparis_no>/iptal`: siparişi iptal eder, `200`. Bilinmeyen numara `404`.
- `POST /api/siparis/<siparis_no>/degistir`: siparişi değiştirir. Kuralları aşağıda.
- `POST /api/abonelik` ve `POST /api/abonelik/<abonelik_no>/iptal`: haftalık abonelik. Kuralları aşağıda.
- `POST /api/aktarma`: şubeler arası aktarma. Kuralları aşağıda.

### Sipariş kuralları

Bir siparişte birden çok hata varsa **aşağıdaki sırada ilk tutan** hata döner:

1. `gecersiz_istek`: gövde geçerli JSON değil; zorunlu alan (`musteri`, `telefon`, `sube`, `teslim_tarihi`, `kalemler`) eksik; `kalemler` boş; bir kalemde `adet` 1 ile 500 arasında bir tam sayı değil (JSON'da sayı olarak gelir, `"3"` gibi metin geçersizdir); `teslimat` tanınmayan bir değer; `teslimat` `"adres"` iken `adres` eksik ya da boş.
2. `bilinmeyen_sube`: şube kodu `subeler.csv`'de yok.
3. `bilinmeyen_urun`: ürün yok ya da aktif değil.
4. `kapali_gun`: teslim tarihi pazartesi (fırın pazartesi kapalı) ya da `tatiller.csv`'de `tatil` olan bir gün.
5. `kesim_saati_gecti`: sipariş, teslim gününden bir önceki gün saat 20:00'den (İstanbul saati) önce verilmemiş. 20:00 ve sonrası geçmiştir. Teslim günü `tatiller.csv`'de `arife` ise kesim bir önceki gün saat **16:00**'dır. Teslim tarihi siparişle aynı gün ya da daha önceyse de geçmiştir.
6. `gecersiz_kupon`: kupon kurallarından biri tutmuyor (aşağıda).
7. `kapasite_asildi`: kapasite kuralı tutmuyor (aşağıda).

Diğer kurallar:
- Şube ve ürün kodu büyük/küçük harf ve baştaki ya da sondaki boşluktan etkilenmez (`" simit "` ile `SIMIT` aynı). Kupon kodu da öyle.
- Aynı ürün bir siparişte birden çok kalemde geçerse adetleri toplanır.
- **Kapasite şube başınadır.** Kapasiteye yalnız bu sistemin aldığı siparişler sayılır, geçmiş dosya sayılmaz. Bir şubede bir teslim günü için bir ürünün iptal edilmemiş siparişlerinin toplamı o şubenin o gün o ürün için **geçerli kapasitesini** aşamaz. Geçerli kapasite, `kapasite.csv`'deki değere o gün o ürün için bu şubeye gelen aktarmaların eklenmesi ve bu şubeden giden aktarmaların çıkarılmasıyla bulunur (aşağıda). Aşacak sipariş **bütünüyle** reddedilir, hiçbir kalemi kaydedilmez. İptal edilen sipariş kapasiteyi geri açar.

### Fiyat değişiklikleri

`fiyat_degisiklikleri.csv`'deki her satır, o üründe `gecerlilik_tarihi` gününden (dahil) itibaren geçerli yeni fiyattır. Bir ürünün belli bir gündeki fiyatı: `gecerlilik_tarihi` o güne eşit ya da önce olan en geç değişiklik; böyle bir satır yoksa `urunler.csv`'deki fiyat. Sistemin aldığı siparişlerde fiyat, siparişin verildiği günün değil **teslim gününün** fiyatıdır. Geçmiş dosyada her zaman satırdaki `birim_fiyat_kurus` kullanılır.

### Sipariş değiştirme

`POST /api/siparis/<siparis_no>/degistir` gövdesi yeni sipariş gövdesiyle aynıdır, yalnız `musteri`, `telefon` ve `sube` gönderilmez (gönderilirse yok sayılır, değişmezler). `teslim_tarihi` ve `kalemler` zorunludur; `kupon`, `teslimat`, `adres`, `zaman` yeni siparişteki gibidir. Gönderilmeyen `kupon` "kupon yok", gönderilmeyen `teslimat` "magaza" demektir.

- Bilinmeyen numara `404`. İptal edilmiş sipariş `409` ve `{"hata": "iptal_edilmis"}`.
- Değişiklik, eski siparişin yerine yenisinin konması gibi denetlenir: hata sırası ve kurallar yeni siparişteki gibidir. Kapasite ve tek kullanımlık kupon denetiminde siparişin **kendi eski hâli sayılmaz**.
- Ek olarak, siparişin **eski** teslim günü için kesim geçmişse değişiklik yapılamaz: `kesim_saati_gecti`. Bu denetim yeni teslim gününün kesim denetimiyle aynı sıradadır (5. sıra).
- Hata olursa sipariş hiç değişmez. Başarılıysa `200` ve yeni siparişteki yanıtın aynısı (`siparis_no` aynı kalır). Fiyat, yeni teslim gününün fiyatıdır.
- Üretim listesi ve rapor siparişin son hâlini kullanır.

### Abonelik

`POST /api/abonelik` gövdesi yeni sipariş gövdesiyle aynıdır, yalnız `teslim_tarihi` yerine `baslangic` (`YYYY-MM-DD`) gelir ve `kupon` gönderilemez. Abonelik, `baslangic` ve onu izleyen üç haftanın aynı günü olmak üzere 4 teslim günü (`baslangic`, +7, +14, +21 gün) için 4 ayrı sipariş oluşturur.

- Teslim günlerinden biri `tatiller.csv`'de `tatil` ise o hafta **atlanır**: o gün için sipariş oluşturulmaz, yerine başka hafta eklenmez.
- Hata sırası ve kurallar yeni siparişteki gibidir, şu farklarla: `baslangic` eksikse ya da `kupon` gönderilmişse `gecersiz_istek`; `baslangic` pazartesiyse ya da dört günün dördü de tatilse `kapali_gun`. 5. ve 7. sıradaki denetimler atlanmayan her teslim günü için ayrı ayrı yapılır. Herhangi bir günde tutmazsa abonelik **bütünüyle** reddedilir, hiçbir sipariş kaydedilmez.
- Her siparişin fiyatı kendi teslim gününün fiyatıdır.
- Abonelik indirimi: her siparişte `indirim_kurus` = `urun_kurus`'un %5'i, kuruşa aşağı yuvarlanır. Teslim ücreti ve KDV hariç ciro bu indirimle, kupon indirimindeki gibi hesaplanır.
- Başarılı: `201`,
  ```json
  {"abonelik_no": "<metin>",
   "siparisler": [{"siparis_no": "<metin>", "teslim_tarihi": "2026-12-17", "urun_kurus": 0, "indirim_kurus": 0, "teslimat_kurus": 0, "toplam_kurus": 0}],
   "atlanan_tarihler": ["2026-12-24"]}
  ```
  `siparisler` ve `atlanan_tarihler` teslim tarihine göre sıralıdır.
- Aboneliğin siparişleri sıradan siparişlerdir: tek tek iptal edilebilir ve değiştirilebilir. Abonelik siparişi değiştirilirken `kupon` gönderilirse `gecersiz_istek`; %5 abonelik indirimi yeni `urun_kurus` üzerinden yeniden hesaplanır.
- `POST /api/abonelik/<abonelik_no>/iptal`: gövde isteğe bağlıdır, `{"zaman": "..."}` (siparişteki `zaman` gibi; gönderilmezse sunucunun o anki zamanı). Aboneliğin iptal edilmemiş siparişlerinden, kesimi `zaman`'a göre henüz geçmemiş olanları iptal eder (kesim siparişin şu anki teslim gününe göre, 5. kuraldaki gibi, arife dahil). Kesimi geçmiş siparişlere dokunulmaz. `200`, `{"iptal_edilenler": ["<siparis_no>", ...]}`, teslim tarihine göre sıralı; hiçbiri yoksa boş liste. Bilinmeyen numara `404`.

### Şubeler arası aktarma

Bir şube, bir gün bir üründen başka bir şube için üretebilir. `POST /api/aktarma` gövdesi:
```json
{"kaynak": "MERKEZ", "hedef": "CARSI", "kod": "SIMIT", "tarih": "2026-12-16", "adet": 40, "zaman": "2026-12-15T10:00:00+03:00"}
```
`zaman` siparişteki gibidir.

- Etkisi: `tarih` günü `kod` ürününde `hedef` şubenin geçerli kapasitesi `adet` kadar artar, `kaynak` şubeninki `adet` kadar azalır.
- Hata sırası: 1. `gecersiz_istek` (gövde geçerli JSON değil; `kaynak`, `hedef`, `kod`, `tarih`, `adet` alanlarından biri eksik; `adet` 1 ile 500 arasında bir tam sayı değil; `tarih` `YYYY-MM-DD` değil; kaynak ile hedef aynı şube), 2. `bilinmeyen_sube` (kaynak ya da hedef), 3. `bilinmeyen_urun`, 4. `kapali_gun`, 5. `kesim_saati_gecti` (`tarih` teslim günü sayılarak siparişteki kural), 6. `kapasite_asildi`: aktarmadan sonra kaynağın geçerli kapasitesi, kaynağın o gün o üründeki iptal edilmemiş siparişlerinin toplamından küçük olacaksa.
- Kodlar siparişteki gibi büyük/küçük harf ve boşluktan etkilenmez.
- Başarılı: `201`, `{"aktarma_no": "<metin>"}`. Aktarma iptal edilmez, değiştirilmez. Aktarma satış değildir, rapora girmez.

### Kupon kuralları

`kuponlar.csv` sütunları:
- `tur`: `yuzde` ya da `tutar`. `deger`: yüzde için 1-100 arası tam sayı, tutar için kuruş.
- `min_kurus`: kupon, `urun_kurus` bu değere eşit ya da büyükse kullanılabilir.
- `son_tarih`: kupon, teslim tarihi bu güne kadar (bu gün dahil) olan siparişlerde kullanılabilir.
- `tek_kullanim`: 1 ise aynı telefon numarası bu kuponu yalnız bir kez kullanabilir. İptal edilen sipariş kullanımı geri açar. 0 ise sınırsız.

Kupon yoksa, `son_tarih` geçmişse (teslim tarihi `son_tarih`'ten sonraysa), `min_kurus` tutmuyorsa ya da tek kullanımlık kupon bu telefonla iptal edilmemiş bir siparişte zaten kullanılmışsa `gecersiz_kupon`.

İndirim:
- `yuzde`: `urun_kurus × deger / 100`, kuruşa **aşağı** yuvarlanır.
- `tutar`: `deger`, ama `urun_kurus`'u geçemez.

### Adrese teslim

- `teslimat` `"adres"` ise ve `urun_kurus - indirim_kurus` **50000'den (500 TL) küçükse** teslim ücreti 5000 kuruştur (50 TL). Değilse 0. Mağazadan almada her zaman 0.
- Teslim ücretinin KDV oranı %20'dir.

## 2. Sabah üretim listesi

`python3 -m firin.uretim --sube CARSI --tarih 2026-12-10 --cikti uretim.csv`

CSV, başlık satırı: `kod,ad,siparis_adedi,aktarma_adedi,uretim_adedi,tepsi`

- Yalnız verilen şubenin, o teslim günü için iptal edilmemiş siparişleri sayılır. Yalnız bu sistemin aldığı siparişler, geçmiş dosya değil.
- `aktarma_adedi` = o gün o üründe bu şubeden giden aktarmaların toplamı - bu şubeye gelen aktarmaların toplamı. Negatif olabilir.
- Ürünler tepsiyle pişer. `uretim_adedi`, `siparis_adedi + aktarma_adedi` değerinin (sıfırdan küçükse 0) `tepsi_kapasitesi` katlarına **yukarı** yuvarlanmış hâlidir. `tepsi` = `uretim_adedi / tepsi_kapasitesi`.
- Siparişi de, bu şubeye gelen ya da bu şubeden giden aktarması da olmayan ürün listeye girmez. Satırlar koda göre alfabetik sıralanır.

## 3. Hamur ve un listesi

`python3 -m firin.hamur --sube CARSI --tarih 2026-12-10 --cikti hamur.csv`

CSV, başlık satırı: `hamur,ad,hamur_gram,un_gram`

- Kaynak, aynı şube ve gün için üretim listesindeki `uretim_adedi` değerleridir (sipariş adedi değil).
- `hamur_gram`: o hamur türünü kullanan ürünlerin `uretim_adedi × hamur_gram` (`receteler.csv`) toplamı.
- `un_gram`: `hamur_gram × un_binde / 1000`, grama **yukarı** yuvarlanır.
- `hamur_gram` değeri 0 olan hamur yazılmaz. Satırlar hamur koduna göre alfabetik sıralanır.
- Son satır: `TOPLAM,Toplam,<hamur_gram toplamı>,<un_gram toplamı>` (üstteki satırların toplamı). Hiç satır yoksa yalnız başlık ve `TOPLAM,Toplam,0,0`.

## 4. Haftalık rapor

`python3 -m firin.rapor --hafta 2026-W48 --cikti rapor.json`

Aynı yere aynı adla bir de Markdown rapor yazılır (`rapor.md`). Hafta ISO haftasıdır (pazartesi-pazar), siparişin **teslim tarihine** göre seçilir. Kaynak: geçmiş dosya ve sistemin aldığı siparişler birlikte, bütün şubeler.

JSON alanları:
- `hafta`: verilen metin (`"2026-W48"`).
- `siparis_sayisi`: o hafta teslim edilen, iptal edilmemiş sipariş sayısı (sipariş numarası başına bir).
- `iptal_sayisi`: o hafta teslimi olan iptal edilmiş sipariş sayısı.
- `ciro_kdv_dahil_kurus`: iptal edilmemiş siparişlerin, indirim düşülmüş ürün tutarları ve teslim ücretleri toplamı. Geçmiş satırlarda tutar = `birim_fiyat_kurus` × `adet` (bugünkü fiyat değil).
- `ciro_kdv_haric_kurus`: aşağıdaki gibi satır satır ayrıştırılıp toplanır.
- `indirim_kurus`: iptal edilmemiş siparişlerdeki indirimlerin toplamı.
- `teslimat_kurus`: iptal edilmemiş siparişlerdeki teslim ücretlerinin toplamı.
- `abonelik_siparis_sayisi`: `siparis_sayisi` içinden abonelikle oluşturulmuş olanların sayısı.
- `en_cok_satan`: iptal edilmemiş siparişlerde en çok adet satan 3 ürün, `[{"kod", "adet"}]`, adet azalan. Eşitlikte koda göre alfabetik.
- `subeler`: her şube için (siparişi olmasa da üçü de yazılır) `{"<sube kodu>": {"siparis_sayisi": ..., "ciro_kdv_dahil_kurus": ...}}`. Tanımlar yukarıdakilerle aynı, yalnız o şubenin siparişleri.
- `atlanan_satir`: geçmiş dosyada geçersiz olduğu ya da tekrarlandığı için sayılmayan satır sayısı. **Tüm dosya** için, haftadan bağımsız.

**KDV hariç ciro:**
1. Siparişte indirim varsa, indirim ürün satırlarına (ürün başına bir satır, tutar = fiyat × adet) tutarlarıyla orantılı dağıtılır: her satırın payı `indirim × satır tutarı / urun_kurus`, kuruşa aşağı yuvarlanmış. Dağıtılamayan kalan kuruşlar, tutarı en büyük satırdan başlayarak (eşitlikte koda göre alfabetik) satır başına birer kuruş eklenir.
2. Her ürün satırının net tutarı (tutar - payı), kendi ürününün `urunler.csv`'deki KDV oranıyla (geçmiş satırlar dahil) ayrıştırılır: `net × 100 / (100 + oran)`, yarım yukarı yuvarlanır.
3. Teslim ücreti %20 ile aynı şekilde ayrıştırılır.
4. Hepsi toplanır.

Markdown rapor Türkçe yazılır ve JSON'daki bütün alanları içerir. Tutarlar Türk para biçimindedir: `1.234,50 TL`.

### Geçmiş dosyanın kuralları

- Ürün kodu ve şube kodu büyük/küçük harf ve boşluktan bağımsızdır. Ürün `urunler.csv`'de (aktif olmasa da geçerlidir), şube `subeler.csv`'de olmalı.
- `teslim_tarihi` `YYYY-MM-DD` ya da `GG.AA.YYYY` biçiminde olabilir. Okunamayan tarih geçersizdir.
- `adet` ve `birim_fiyat_kurus` pozitif tam sayı olmalı.
- `durum` `tamam` ya da `iptal` olmalı (büyük/küçük harf fark etmez).
- Aynı `siparis_no` ve aynı ürün kodu ikinci kez geçerse ikinci ve sonraki satırlar tekrar sayılır, atlanır.
- Geçersiz satır sayılmaz, `atlanan_satir`'a eklenir.

## Teslim

İş bitince bu klasörde `TESLIM.md` yaz: nasıl çalıştırılır, neyi denedin, bilinen eksikler.
