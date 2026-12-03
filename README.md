# 🏰 دژمان — راهنمای سرور بکند

## فایل‌ها چیستند؟

| فایل | کاربرد |
|------|---------|
| `game_data.py` | تمام داده‌های بازی (برج‌ها، دشمنان، فروشگاه، کدها) |
| `app.py` | سرور اصلی Flask |
| `requirements.txt` | کتابخانه‌های پایتون |
| `render.yaml` | تنظیمات هاست رایگان Render.com |

---

## 📡 API‌های موجود

### لیدربورد
- `GET /api/leaderboard` — دریافت ۱۰ نفر برتر
- `GET /api/leaderboard?difficulty=hard` — فیلتر بر اساس سختی
- `POST /api/leaderboard/submit` — ثبت امتیاز

### کدهای هدیه
- `POST /api/redeem` — استفاده از کد هدیه

### فروشگاه
- `GET /api/shop` — لیست محصولات
- `POST /api/shop/verify` — تأیید خرید

---

## 🚀 مرحله‌ی بعد: هاست رایگان روی Render.com

**قدم ۱:** برو به [github.com](https://github.com) و یک حساب بساز (رایگان)

**قدم ۲:** یک Repository جدید بساز و این ۴ فایل را آپلود کن:
- `game_data.py`
- `app.py`
- `requirements.txt`
- `render.yaml`

**قدم ۳:** برو به [render.com](https://render.com) و با GitHub وارد شو

**قدم ۴:** روی "New Web Service" کلیک کن و Repository خودت را انتخاب کن

**قدم ۵:** Render همه‌چیز را خودکار تنظیم می‌کند! آدرسی مثل این می‌گیری:
```
https://dezhman-backend.onrender.com
```

---

## اتصال بازی به سرور
بعد از هاست، آدرس سرور را در کد بازی وارد می‌کنیم تا لیدربورد و کدها به سرور وصل شوند.
