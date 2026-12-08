# Hesap, iş tablosu

**Hesabı kişiye göre değil işe göre ayır.** "bir kişinin hesabı" yerine "raporlama işinin hesabı" de. Bir hesap limite gelince yalnız o iş durur, diğerleri akar; kimin ne yaptığı değil hangi işin ne kadar tükettiği görünür.

Modeli ad ile değil katman ile seç: **ucuz** (toplu, basit, tekrarlı iş), **orta** (günlük uygulama), **pahalı** (plan, mimari, zor karar).

| Proje / iş | Hesap | Araç | Model katmanı |
|---|---|---|---|
| Aylık rapor üretimi | hesap-rapor | Claude Code | orta |
| Rapor kontrolü, inceleme | hesap-rapor | Claude Code (ayrı oturum) | pahalı |
| Yeni özellik planı | hesap-gelistirme | Claude Code | pahalı |
| Özelliğin kodlanması | hesap-gelistirme | Claude Code | ucuz ya da orta |
| Toplu veri temizliği, sınıflama | hesap-toplu | Claude Code ya da ikinci araç | ucuz |
| Yedek: ana hesap limite geldi | hesap-yedek | ikinci araç | orta |

## Nasıl kullanılır

1. Kendi işlerini satır satır yaz.
2. Her işe bir hesap ismi ver (kişi adı değil iş adı).
3. Limite takıldığın işi işaretle; takılan hesabın işini bölmeyi ya da yedeğe almayı düşün.
4. İkinci araç kullanıyorsan aynı kural ve hafıza dosyalarını okuduğundan emin ol.

Not: aboneliğini başkasına devretme ya da paylaşma; her hesap kendi sahibinin kullanımı içindir ve sağlayıcının koşullarına uymalıdır.
