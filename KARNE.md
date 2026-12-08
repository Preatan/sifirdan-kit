# Karne

Kurduktan sonra kendi sistemini ölç. Her adım için tek ölçü. Ölçemediysen — yaz. Ölçtün ve sonuç sıfırsa 0 yaz.

| # | Adım | Senin ölçün | Senin değerin | Referans |
|---|---|---|---|---|
| 1 | Tek araç | Kaç ayrı yapay zekâ aboneliğin ve aracın açık? | | 1 · Claude Code |
| 2 | Kural dosyası | `wc -l AGENTS.md` (satır sayısı) | | 29 satır (demo) · 57 (benim) |
| 3 | Hafıza | Yeni oturumda "dün nerede kaldık?" sorusuna doğru cevap geldi mi (evet/hayır); `python3 olc.py --hafiza hafiza` kırık bağlantı sayısı | | evet · 0 (demo) |
| 4 | Hesaplar | Son 4 haftada kaç kez limite takıldın | | — (ölçülmedi) |
| 5 | Bağlam | `python3 olc.py --gun 7` : istek başına ortalama bağlam ve 300K üstü istek oranı | | 170.419 · %11,9 (23-29 Kasım 2026, benim kayıtlarım) |
| 6 | Ekip | Son 10 "geçti" cümlenin kaçında gerçek çıktı vardı | | — (ölçülmedi) |

Referans sütunu videodaki kurulumun değerleri. Çizgi, ölçülmediği anlamına gelir.
