---
ad: Veri kaynağı kararı
katman: proje
tarih: 2026-11-26
---

Aylık satış dosyaları `veri/YYYY-AA.csv` adıyla durur, elle düzenlenmez.
Mükerrer satır çıkarılır, boş adet ciroya girmez ve raporda sayısı yazılır.
USD satırları için kur her raporda açıkça belirtilir.

**Neden:** ilk rapor boş adeti 0 saydı ve toplamı yanlış çıkardı.
**Sıradaki iş:** şube adlarını tek biçime getiren küçük bir fonksiyon.
