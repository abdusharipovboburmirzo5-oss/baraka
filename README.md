# Baraka — ortib qolgan ovqatni kerakli odamga

Oziq-ovqat isrofgarchiligiga qarshi platforma. Oshxona, nonvoyxona yoki oddiy oila ortib qolgan ovqatni
eʼlon qiladi, yaqin atrofdagi odam esa uni band qilib, olib ketadi.

## Ishga tushirish

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # demo maʼlumotlar (demo / demo12345)
python manage.py runserver
```

- Sayt: http://127.0.0.1:8000/
- API (brauzerda chiroyli koʻrinadi): http://127.0.0.1:8000/api/
- Admin: `python manage.py createsuperuser`, soʻng http://127.0.0.1:8000/admin/
- Testlar: `python manage.py test`

## API

| Metod | Manzil | Vazifasi |
|---|---|---|
| POST | `/api/register/` | Roʻyxatdan oʻtish, token qaytaradi |
| POST | `/api/login/` | Kirish, token qaytaradi |
| GET | `/api/stats/` | Qutqarilgan porsiyalar, CO₂, faol eʼlonlar |
| GET | `/api/offers/` | Faol eʼlonlar. Filtrlar: `category`, `city`, `search`, `ordering`, `mine=1` |
| POST | `/api/offers/` | Yangi eʼlon (token kerak) |
| POST | `/api/offers/{id}/claim/` | Band qilish |
| POST | `/api/offers/{id}/release/` | Bandni bekor qilish |
| POST | `/api/offers/{id}/collect/` | Olib ketilganini tasdiqlash (faqat egasi) |

Token bilan soʻrov: `Authorization: Token <token>`.

## Muhim qoidalar

- Eʼlonni bir vaqtda ikki kishi band qila olmaydi (tranzaksiya bilan himoyalangan).
- Aloqa maʼlumoti (telefon/Telegram) faqat eʼlon egasi va band qilgan kishiga koʻrinadi.
- Muddati oʻtgan eʼlonlar roʻyxatda koʻrinmaydi.
- CO₂ hisobi taxminiy: 1 porsiya ≈ 0,4 kg ovqat, 1 kg isrof ovqat ≈ 2,5 kg CO₂.

## Keyingi qadamlar

Rasm yuklash, xarita (koordinatalar), Telegram bot orqali bildirishnoma, PostgreSQL va deploy.
