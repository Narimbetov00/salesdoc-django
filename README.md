# SalesDoc Python SDK & Django Integration

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)](https://www.python.org/)
[![Django](https://img.shields.io/badge/django-4.2%20%7C%205.0%20%7C%205.1-green)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**SalesDoc API V2** uchun professional, qat'iy tiplashtirilgan (type-safe) va ishlab chiqarishga tayyor (production-ready) Python SDK hamda Django integratsiya kutubxonasi.

---

## 🚀 Asosiy Imkoniyatlar

- **Clean Architecture & OOP:** Facade va Gateway patternlari asosida toza servislar ajratilishi (`client.products`, `client.orders`, `client.stock`, `client.finance`).
- **Framework-Agnostic Core:** Kutubxona yadrosi sof Python'da ishlaydi (istalgan FastAPI, Flask, Celery yoki konsol skriptida foydalanish mumkin).
- **Django Native:** `salesdoc_django` ilovasi orqali `settings.py` dan avtomatik sozlanish, `python manage.py salesdoc_ping` buyrug'i.
- **Distributed Token Management:** Gunicorn va Celery kabi ko'p jarayonli (multiprocess) muhitda tokenni markazlashgan Django Cache (Redis / Memcached) orqali sinxron boshqarish.
- **Auto-Retry & Backoff:** 429 (Rate Limit) va 5xx tarmoq xatoliklarida avtomatik Exponential Backoff bilan qayta urinish.
- **Batch Chunking (250 items):** SalesDoc `407 Limit error` xatosidan himoya — katta massivlarni avtomatik 250 tadan bo'laklarga ajratib ketma-ket yuboradi.
- **Auto-Paginator Generator:** Katta hajmdagi ma'lumotlarni (`iter_all()`) yordamida sahifalashni o'zi boshqaruvchi qulay Python generatori.
- **Pre-flight Validation:** Buyurtma va hujjatlarni API ga jo'natishdan oldin mahalliy darajada qat'iy tekshirish.
- **Dry Run Mode:** Test muhitida real o'zgartirish kiritmasdan sinov o'tkazish imkoniyati.

---

## 📦 O'rnatish

Kutubxonani loyihangizga pip orqali o'rnating:

```bash
# Standart Python loyihasi uchun
pip install salesdoc-python

# Django qo'shimchalari bilan birga
pip install "salesdoc-python[django]"
```

Mahalliy ishlab chiqish uchun:
```bash
pip install -e .
```

---

## 🛠️ 1. Sof Python'da Ishlatish (Standart SDK)

```python
from salesdoc import SalesDocClient, PeriodFilter

# 1. Mijozni yaratish
client = SalesDocClient(
    base_url="https://company.salesdoc.io",
    login="your_api_login",
    password="your_api_password",
    filial_id="0",  # yoki filial kodi
)

# 2. Ulanishni tekshirish
print(client.ping())

# 3. Tovarlarni generator orqali aylanib chiqish (avtomatik paginatsiya)
for product in client.products.iter_all():
    print(f"[{product.code_1c}] {product.name}")

# 4. Yangi buyurtma yaratish
order = client.orders.create({
    "client_id": "d0_12345",
    "delivery_date": "2026-10-10",
    "items": [
        {"product_id": "d0_987", "qty": 10, "price": 45000},
        {"product_id": "d0_988", "qty": 2, "price": 120000},
    ],
})
print("Buyurtma yaratildi:", order)
```

---

## 🌐 2. Django Loyihasida Ishlatish

### 1. `settings.py` ga qo'shish

```python
INSTALLED_APPS = [
    ...,
    "salesdoc_django",
]

SALESDOC = {
    "BASE_URL": "https://company.salesdoc.io",
    "LOGIN": "api_user",
    "PASSWORD": "secret_password",
    "FILIAL_ID": "0",  # filialsiz bo'lsa "0"
    "TIMEOUT": 30.0,
    "MAX_RETRIES": 3,
    "DRY_RUN": False,
    "CACHE_ALIAS": "default",  # Redis yoki Memcached kesh nomi
}
```

### 2. Ulanishni tekshirish va ma'lumotlarni ko'rish (Management Commands)

Terminalda ulanishni tekshirish:
```bash
python manage.py salesdoc_ping
```

Ma'lumotlarni terminal orqali tekshirish/sinxron qilish:
```bash
# Tovarlarni ko'rish
python manage.py salesdoc_sync --resource products --limit 20

# Mijozlarni ko'rish
python manage.py salesdoc_sync --resource clients --limit 20

# Ombor qoldiqlarini ko'rish
python manage.py salesdoc_sync --resource stock --limit 20
```

### 3. Django View yoki Celery Task ichida foydalanish

```python
# tasks.py yoki views.py
from salesdoc_django import get_salesdoc_client

def sync_stock_to_salesdoc():
    client = get_salesdoc_client()
    
    # 500 ta tovar qoldig'i (avtomatik 250 tadan bo'laklanadi)
    stocks_to_update = [
        {"product_code_1C": f"PROD_{i}", "qty": 100}
        for i in range(500)
    ]
    
    result = client.stock.set_stock(stocks_to_update)
    print(f"Yangilandi: {result['result']['completed']} ta qoldiq")
```

---

## 📂 Arxitektura Modullari

| Modul | Vazifasi |
|---|---|
| `salesdoc.client` | Markaziy Facade sinfi (`SalesDocClient`) |
| `salesdoc.transport` | HTTP transport, avtomatik retry, auto-reauth va xatolar taqsimoti |
| `salesdoc.auth` | Token boshqaruvi va Distributed Lock (`BaseTokenStorage`) |
| `salesdoc.rate_limiter` | API cheklovlari va vaqt oynalarini lokal nazorat qilish |
| `salesdoc.pagination` | Sahifalarni avtomatik aylanib beruvchi `Paginator` generatori |
| `salesdoc.models` | Pydantic v2 DTO modellari (`OrderDTO`, `ProductDTO`, `ClientDTO` va h.k.) |
| `salesdoc.services.products` | Tovarlar, narxlar, kategoriyalar, o'lchov birliklari (`ProductsService`) |
| `salesdoc.services.orders` | Buyurtmalar, statuslar, kodlar, vozvratlar va almashtirishlar (`OrdersService`) |
| `salesdoc.services.stock` | Omborlar, qoldiqlar, kirim, spisaniye va filiallararo ko'chirish (`StockService`) |
| `salesdoc.services.finance` | To'lovlar, kassa, balanslar va qarzlar (`FinanceService`) |
| `salesdoc.services.photos` | Mahsulot fotosuratlarini olish va Base64 yuklash (`PhotosService`) |
| `salesdoc.services.references`| Filiallar, agentlar, ekspeditorlar, supervayzerlar, brendlar, tashriflar (`ReferencesService`) |
| `salesdoc_django` | Django integratsiya qatlami (AppConfig, Settings loader, Distributed cache storage, CLI buyruqlari) |

---

## 🧪 Sinovlar (Unit Tests)

Testlarni ishga tushirish uchun:

```bash
pytest
```

---

## 📄 Litsenziya

Ushbu loyiha [MIT](LICENSE) litsenziyasi ostida taqdim etiladi.
