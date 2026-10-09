"""SalesDoc — Django View va Celery Task namunasi."""
from django.http import JsonResponse
from salesdoc_django import get_salesdoc_client


def get_products_view(request):
    """Django View orqali tovarlar ro'yxatini qaytarish."""
    client = get_salesdoc_client()

    products_list = []
    # Dastlabki 50 ta tovarni olish
    for idx, prod in enumerate(client.products.iter_all()):
        if idx >= 50:
            break
        products_list.append({
            "code_1c": prod.code_1c,
            "name": prod.name,
            "category_id": prod.category_id,
        })

    return JsonResponse({"status": "ok", "products": products_list})


# Celery fon vazifasi namunasi
def sync_orders_task():
    """SalesDoc'dan yangi buyurtmalarni yuklab olish va Django bazasiga saqlash."""
    client = get_salesdoc_client()

    # So'nggi 24 soat ichidagi yangilangan buyurtmalar
    for order in client.orders.iter_all():
        # Django model bilan ishlash (masalan Order.objects.update_or_create(...))
        pass
