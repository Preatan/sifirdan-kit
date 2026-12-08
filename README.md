# Yapay zekâya sıfırdan başlangıç kiti

Claude Code ile kurulacak altı adımlık bir düzen: **tek araç, kısa kural dosyası, üç katmanlı hafıza, işe göre ayrılmış hesaplar, bağlam yönetimi, planlayan/uygulayan/inceleyen ekip.** Bu depo o düzenin kopyala-yapıştır dosyalarıdır. Bu depodaki betikler hiçbir yere veri göndermez.

## Altı adım ve dosyalar

| Adım | Ne | Dosya |
|---|---|---|
| 1 | Tek araç, tek hesap ile başla | `hesap_is_tablosu.md` (hangi iş hangi araç) |
| 2 | Kısa kural dosyası | `CLAUDE.md`, `kurallar/rapor.md`, `kurallar/kod.md` |
| 3 | Üç katmanlı hafıza | `hafiza/` (`genel/`, `proje/`, `musteri/`, her birinde `INDEKS.md`), `hafiza/NASIL.md` |
| 4 | Hesabı kişiye değil işe göre ayır | `hesap_is_tablosu.md` |
| 5 | Bağlamı yönet | `kanca/baglam_uyari.py`, `kanca/AYAR.md`, `devir_notu.md`, `olc.py` |
| 6 | Planlayan, uygulayan, inceleyen ayrı olsun | `CLAUDE.md` içindeki 6. kural, `hesap_is_tablosu.md`, `KARNE.md` son satır |

## Dosyalar ne işe yarar

- `CLAUDE.md`: her oturumda otomatik okunan kural dosyası şablonu. Kısa tutulur; ayrıntı `kurallar/` altına gider.
- `kurallar/rapor.md`, `kurallar/kod.md`: iş türüne göre okunan kısa kurallar.
- `hafiza/`: modelin dünü hatırlaması için üç katman. Genel bilgi, proje bilgisi, müşteri bilgisi ayrı durur. `NASIL.md` karar sorusunu ve kurulumu anlatır.
- `kanca/baglam_uyari.py`: bağlam eşiği aşılınca uyaran Claude Code kancası. Hiçbir şeyi durdurmaz. Ayar için `kanca/AYAR.md`.
- `devir_notu.md`: oturum bitince doldurulan not. Yeni oturum buradan başlar.
- `hesap_is_tablosu.md`: iş, hesap, araç ve model katmanı tablosu.
- `olc.py`: kendi oturum kayıtlarından ortalama bağlamı, eşik üstü oranı ve alt ajan açılış yükünü ölçer. Yalnız yerelde okur.
- `KARNE.md`: altı ölçülük karne. Kitin asıl çıktısı budur.

## Kurulum

1. Bir proje klasörü seç. `CLAUDE.md`, `kurallar/`, `hafiza/`, `devir_notu.md` dosyalarını **proje köküne** kopyala.
2. Genel kuralların tüm projelerde geçerli olmasını istersen `CLAUDE.md` dosyasını `~/.claude/CLAUDE.md` olarak da koyabilirsin (kısa halini). Bu durumda `kurallar/`, `hafiza/` ve `devir_notu.md` gibi göreli yollar yalnız proje kökünde çözülür.
3. `kanca/baglam_uyari.py` dosyasını `~/.claude/kanca/` altına kopyala, `kanca/AYAR.md` içindeki bloğu `~/.claude/settings.json` dosyasına ekle.
4. `hafiza/NASIL.md` içindeki "CLAUDE.md'ye eklenecek satırlar" bloğunu, `CLAUDE.md` içindeki Hafıza bölümünün yerine koy.
5. Ölçüm için `python3 olc.py --gun 7` çalıştır, sonucu `KARNE.md` içine yaz.

Python 3.9 ve üzeri (3.9 ve 3.12'de denendi), ek paket gerekmez. Kurulum notları macOS ve Linux içindir; Windows'ta yol ve python komutu farklı olabilir.

## Karne

Kurduktan sonra `KARNE.md` dosyasını doldur: altı adım, altı ölçü. Sonucu yorumlarda paylaşabilirsin.

## Sonraki bölümler

- [`gun03/`](gun03/README.md): Tek ajan mı, ekip mi? Gizli test yöntemi, rol dosyaları, beş ajan düzeni ve deneyi tekrar koşmak için örnek iş.
