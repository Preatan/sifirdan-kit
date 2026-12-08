# Yapay zekâya sıfırdan başlangıç kiti

Claude Code ile kurulacak altı adımlık bir düzen: **tek araç, kısa kural dosyası, üç katmanlı hafıza, işe göre ayrılmış hesaplar, bağlam yönetimi, planlayan/uygulayan/inceleyen ekip.** Bu depo o düzenin kopyala-yapıştır dosyalarıdır. Bu depodaki betikler hiçbir yere veri göndermez.

## Altı adım ve dosyalar

| Adım | Ne | Dosya |
|---|---|---|
| 1 | Tek araç, tek hesap ile başla | `hesap_is_tablosu.md` (hangi iş hangi araç) |
| 2 | Kısa kural dosyası | `AGENTS.md`, `kurallar/rapor.md`, `kurallar/kod.md` |
| 3 | Üç katmanlı hafıza | `hafiza/` (`genel/`, `proje/`, `musteri/`, her birinde `INDEKS.md`), `hafiza/NASIL.md` |
| 4 | Hesabı kişiye değil işe göre ayır | `hesap_is_tablosu.md` |
| 5 | Bağlamı yönet | `kanca/baglam_uyari.py`, `kanca/AYAR.md`, `devir_notu.md`, `olc.py` |
| 6 | Planlayan, uygulayan, inceleyen ayrı olsun | `AGENTS.md` içindeki 6. kural, `hesap_is_tablosu.md`, `KARNE.md` son satır |

## Dosyalar ne işe yarar

- `AGENTS.md`: her oturumda otomatik okunan kural dosyası şablonu. Kısa tutulur; ayrıntı `kurallar/` altına gider. Kuralların ve hafıza talimatının tek kaynağı budur.
- `CLAUDE.md` ve `.gemini/settings.json`: Claude Code ile Gemini CLI'ın da `AGENTS.md`'yi okumasını sağlayan bağlantılar. İçine kural yazma.
- `kurallar/rapor.md`, `kurallar/kod.md`: iş türüne göre okunan kısa kurallar.
- `hafiza/`: modelin dünü hatırlaması için üç katman. Genel bilgi, proje bilgisi, müşteri bilgisi ayrı durur. `NASIL.md` karar sorusunu ve kurulumu anlatır.
- `kanca/baglam_uyari.py`: bağlam eşiği aşılınca uyaran Claude Code kancası. Hiçbir şeyi durdurmaz. Ayar için `kanca/AYAR.md`.
- `devir_notu.md`: oturum bitince doldurulan not. Yeni oturum buradan başlar. Her oturum en üste kendi kartını açar ve yalnız onu düzenler; böylece aynı klasörde iki araç ya da iki oturum çalışırken biri ötekinin notunu silmez.
- `hesap_is_tablosu.md`: iş, hesap, araç ve model katmanı tablosu.
- `olc.py`: kendi oturum kayıtlarından ortalama bağlamı, eşik üstü oranı ve alt ajan açılış yükünü ölçer. Yalnız yerelde okur. `--hafiza hafiza` ile indeksleri denetler: dosyası silinmiş kayıt, 150 karakteri aşan satır, indekse girmemiş kayıt. Bu denetim oturum kaydı okumaz, her araçta çalışır.
- `KARNE.md`: altı ölçülük karne. Kitin asıl çıktısı budur.

## Kurulum

1. Bir proje klasörü seç. `AGENTS.md`, `CLAUDE.md`, `.gemini/`, `kurallar/`, `hafiza/`, `devir_notu.md` dosyalarını **proje köküne** kopyala.
2. Genel kuralların tüm projelerde geçerli olmasını istersen `AGENTS.md`'nin kısa halini kullandığın aracın genel dosyasına koy (tablo aşağıda). Bu durumda `kurallar/`, `hafiza/` ve `devir_notu.md` gibi göreli yollar yalnız proje kökünde çözülür.
3. `kanca/baglam_uyari.py` dosyasını `~/.claude/kanca/` altına kopyala, `kanca/AYAR.md` içindeki bloğu `~/.claude/settings.json` dosyasına ekle.
4. `hafiza/NASIL.md` içindeki "AGENTS.md'ye eklenecek satırlar" bloğunu, `AGENTS.md` içindeki Hafıza bölümünün yerine koy.
5. Ölçüm için `python3 olc.py --gun 7` çalıştır, sonucu `KARNE.md` içine yaz.

Python 3.9 ve üzeri (3.9 ve 3.12'de denendi), ek paket gerekmez. Kurulum notları macOS ve Linux içindir; Windows'ta yol ve python komutu farklı olabilir.

## Hangi araçta çalışır

Kurallar ve hafıza talimatı tek dosyada, `AGENTS.md` içinde. Hafızanın kendisi düz Markdown dosyaları. Araç değiştirince aynı klasörü açman yeterli, hiçbir şey taşınmaz.

| Araç | Proje kökünde ne okur | Tüm projeler için genel dosya | Durum |
|---|---|---|---|
| Claude Code | `CLAUDE.md`, o da `@AGENTS.md` ile `AGENTS.md`'yi içe aktarır | `~/.claude/CLAUDE.md` | Denendi |
| Antigravity (`agy`) | `AGENTS.md` | — | Denendi |
| Codex | `AGENTS.md` (en çok 32 KiB) | `~/.codex/AGENTS.md` | Belgeye göre, denenmedi |
| Gemini CLI | `.gemini/settings.json` ile `AGENTS.md` | `~/.gemini/GEMINI.md` | Belgeye göre, denenmedi |
| Cursor ve öteki araçlar | Çoğu `AGENTS.md` okur | — | Denenmedi, aracın belgesine bak |

"Denendi": proje kökünde yalnız bu dosyalar varken araca dosya okuma izni vermeden kural dosyasındaki bir kelimeyi sorduk, doğru cevap geldi.

`AGENTS.md` yanına ayrıca dolu bir `CLAUDE.md` koyma. Claude Code o zaman `AGENTS.md`'yi okumaz ve iki kural dosyası ayrışır.

Yalnız Claude Code'a bağlı iki parça var. Kanca (`kanca/baglam_uyari.py`) Claude Code'un kanca düzenini kullanır. `olc.py`'nin bağlam ölçümü de Claude Code oturum kayıtlarını okur; `--hafiza` denetimi her araçta çalışır. Öteki araçlarda kurallar ve hafıza çalışır, kanca ve bağlam ölçümü çalışmaz.

## Karne

Kurduktan sonra `KARNE.md` dosyasını doldur: altı adım, altı ölçü. Sonucu yorumlarda paylaşabilirsin.

## Sonraki bölümler

- [`gun03/`](gun03/README.md): Tek ajan mı, ekip mi? Gizli test yöntemi, rol dosyaları, beş ajan düzeni ve deneyi tekrar koşmak için örnek iş.
