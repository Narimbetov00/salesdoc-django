"""SalesDoc SDK — Standart Python'da foydalanish namunasi."""
import os
from salesdoc import PeriodFilter, SalesDocClient
from salesdoc.exceptions import SalesDocError


def main():
    # 1. Mijozni yaratish (haqiqiy ma'lumotlar bilan to'ldiring yoki .env dan oling)
    base_url = os.getenv("SALESDOC_BASE_URL", "https://your-company.salesdoc.io")
    login = os.getenv("SALESDOC_LOGIN", "api_user")
    password = os.getenv("SALESDOC_PASSWORD", "secret_pass")

    client = SalesDocClient(
        base_url=base_url,
        login=login,
        password=password,
        filial_id="0",  # filialsiz bo'lsa "0", aks holda filial kodi
        dry_run=True,   # Test uchun xavfsiz simulyatsiya (haqiqiy yozish bo'lmaydi)
    )

    print(f"SalesDoc mijoz yaratildi (Base URL: {base_url}, Dry Run: {client.transport.dry_run})")

    # 2. Tovarlarni avtomatik paginatsiya orqali o'qish (Generator)
    print("\n1. Tovarlar ro'yxati:")
    try:
        for idx, product in enumerate(client.products.iter_all()):
            print(f"  [{product.code_1c or product.sd_id}] {product.name}")
            if idx >= 5:
                break
    except SalesDocError as exc:
        print(f"  [Xabar] Real serverga ulanish tekshiruvi: {exc}")

    # 3. Yangi buyurtma yaratish (Dry run rejimida xavfsiz simulyatsiya)
    print("\n2. Buyurtma yaratish sinovi:")
    new_order = {
        "client_id": "d0_1001",
        "delivery_date": "2026-10-15",
        "items": [
            {"product_id": "d0_501", "qty": 10, "price": 25000},
            {"product_id": "d0_502", "qty": 2, "price": 100000},
        ],
    }
    try:
        res = client.orders.create(new_order)
        print("  Natija:", res)
    except SalesDocError as exc:
        print(f"  [Xatolik]: {exc}")

    # 4. Katta hajmdagi ombor qoldiqlarini yangilash (Avtomatik 250 tadan bo'laklanadi)
    print("\n3. 300 ta tovar qoldig'ini yangilash (Avtomatik 250 tadan chunking):")
    stock_updates = [
        {"product_code_1C": f"PROD_{i}", "warehouse_id": "wh_1", "qty": 50}
        for i in range(300)
    ]
    try:
        stock_res = client.stock.set_stock(stock_updates)
        print("  Qoldiqlar natijasi:", stock_res)
    except SalesDocError as exc:
        print(f"  [Xatolik]: {exc}")


if __name__ == "__main__":
    main()
