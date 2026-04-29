# Agro Press Bot

Telegram bot turli formatdagi rasmlarga Agro Press logotiplarini qo'yib beradi va natijani hujjat sifatida sifatli qaytaradi.

Qo'llab-quvvatlanadigan asosiy formatlar: JPG/JPEG, PNG, WEBP, BMP, TIFF, GIF birinchi kadri, HEIC/HEIF. Maksimal sifat uchun rasmni Telegramda oddiy photo emas, file/document sifatida yuboring.

## Auto Adaptation

Bot rasmni platforma formatlariga `Smart Cover` usulida moslaydi. Target formatda blur fon, yon bo'sh joy yoki ramka bo'lmaydi: rasmning o'zi formatni to'liq egallaydi. Turli aspect ratio sababli target formatga sig'magan chet qismlar minimal crop qilinishi mumkin.

Presetlar:

- `Original` - rasm original o'lchamda qoladi.
- `Telegram Post` - 1280x720.
- `Telegram Square` - 1080x1080.
- `Instagram Feed` - 1080x1080.
- `Instagram Portrait` - 1080x1350.
- `Instagram Story` - 1080x1920.
- `Full HD` - 1920x1080.
- `Hammasi` - barcha formatlarni ZIP qilib qaytaradi.

## Ishga tushirish

1. Kerakli paketlarni o'rnating:

```bash
python3 -m pip install -r requirements.txt
```

2. `.env.example` asosida `.env` fayl yarating va bot tokenini yozing:

```env
BOT_TOKEN=123456789:telegram_bot_token
ADMIN_IDS=
LOG_LEVEL=INFO
MAX_UPLOAD_MB=50
MAX_IMAGE_PIXELS=150000000
MAX_OUTPUT_DIMENSION=0
JPEG_QUALITY=95
```

`ADMIN_IDS` bo'sh bo'lsa, bot hamma foydalanuvchiga ochiq bo'ladi. Ichki foydalanish uchun Telegram user IDlarni vergul bilan yozing:

```env
ADMIN_IDS=123456789,987654321
```

Sifat sozlamalari:

- `MAX_UPLOAD_MB` - Telegramdan qabul qilinadigan fayl hajmi limiti.
- `MAX_IMAGE_PIXELS` - rasmning umumiy piksel limiti. Juda katta rasmlar server xotirasini to'ldirmasligi uchun kerak.
- `MAX_OUTPUT_DIMENSION=0` - original o'lcham saqlanadi. Masalan, `4000` yozilsa, uzun tomoni 4000px gacha kichrayadi.
- `JPEG_QUALITY=95` - JPEG natija sifati.

3. Botni ishga tushiring:

```bash
python3 main.py
```

Eski nomlar ham ishlaydi:

```bash
python3 Oxirgi.py
python3 bot.py
```

## Tuzilma

- `app/config.py` - konfiguratsiya va `.env` sozlamalari.
- `app/handlers/` - Telegram xabar handlerlari.
- `app/services/image_processor.py` - rasmga logotip qo'yish logikasi.
- `app/storage/user_settings.py` - foydalanuvchi tanlovlarini saqlash.
- `assets/logos/` - ishlatiladigan logotiplar.

## Muhim xavfsizlik

Oldin token kod ichida ochiq turardi. BotFather orqali eski tokenni bekor qilib, yangi tokenni faqat `.env` faylida saqlang.
