# Bağlam kancası ayarı

`baglam_uyari.py` her araç çağrısından sonra çalışır, bağlam eşiği aşıldıysa uyarır. Hiçbir şeyi durdurmaz.

## Kurulum

1. Dosyayı kopyala:

```
mkdir -p ~/.claude/kanca
cp kanca/baglam_uyari.py ~/.claude/kanca/
```

2. `~/.claude/settings.json` dosyasına şu bloğu ekle (başka `hooks` ayarın varsa `PostToolUse` listesine bu girişi ekle):

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$HOME/.claude/kanca/baglam_uyari.py\""
          }
        ]
      }
    ]
  }
}
```

3. Yeni bir Claude Code oturumu aç. Ayarlar oturum açılırken okunur.

## Eşik

Varsayılan eşik 300000 token. Değiştirmek için ortam değişkeni:

```
export BAGLAM_ESIK=300000
```

Değişkeni `claude` başlatılmadan önce, aynı kabukta ver. Çalışan bir oturum sonradan verilen değeri görmez. `CLAUDE_CONFIG_DIR` kullanıyorsan bu dosyadaki `~/.claude` yerine o dizini kullan.

Denemek için düşük bir değer ver (ör. `BAGLAM_ESIK=1000`), yeni oturumda **iki** araç çağrısı yaptır (ör. iki ayrı `ls`). İlk çağrıda kanca sessiz kalabilir: oturum kaydına henüz asistan mesajı yazılmamış olur, ölçecek bir şey yoktur. Uyarı ikinci çağrıda çıkar. Denemeden sonra eşiği eski değerine döndür.

## Nasıl çalışır

- Bağlam, oturum kaydındaki son assistant mesajının `usage` alanından hesaplanır: `input_tokens` + `cache_read_input_tokens` + `cache_creation_input_tokens`. Tahmin değil, ölçümdür.
- Eşik aşılınca hem sana hem modele kısa uyarı gider. Aynı uyarı her çağrıda tekrarlanmaz; bağlam 50K daha büyüyünce yeniden çıkar. Durum, geçici dizinde küçük bir dosyada tutulur.
- Hata olursa kanca sessiz çıkar, oturumu bozmaz.
