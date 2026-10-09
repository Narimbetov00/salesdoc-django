"""Tests for SalesDoc Domain Services & Batching."""
import httpx
import pytest

from salesdoc.client import SalesDocClient
from salesdoc.exceptions import ValidationError
from salesdoc.models.orders import OrderDTO, OrderItemDTO
from salesdoc.pagination import Paginator


def test_order_preflight_validation():
    """Buyurtma yuborishdan oldingi qat'iy tekshiruvlar."""
    client = SalesDocClient(base_url="https://demo.salesdoc.io", token="t", user_id="u")

    # Mijozsiz buyurtma
    with pytest.raises(ValidationError, match="mijoz identifikatori"):
        client.orders.create({"items": [{"product_id": "1", "qty": 1, "price": 100}]})

    # Tovarsiz buyurtma
    with pytest.raises(ValidationError, match="kamida 1 dona tovar"):
        client.orders.create({"client_id": "c1", "items": []})

    # Miqdori 0 yoki manfiy bo'lgan tovar
    with pytest.raises(ValidationError, match="musbat bo'lishi shart"):
        client.orders.create({
            "client_id": "c1",
            "items": [{"product_id": "1", "qty": 0, "price": 100}],
        })


def test_batch_chunking_for_set_product():
    """250 tadan ortiq tovarlar avtomatik 250 tadan bo'laklarga ajratilib yuborilishi."""
    requests_received = []

    def handler(request: httpx.Request) -> httpx.Response:
        import json
        body = json.loads(request.read().decode("utf-8"))
        requests_received.append(body)
        prods = body.get("data", {}).get("products", [])
        return httpx.Response(
            200,
            json={
                "status": True,
                "result": {"completed": len(prods), "error": 0, "data": {"products": []}},
            },
        )

    mock_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = SalesDocClient(base_url="https://demo.salesdoc.io", token="t", user_id="u")
    client.transport._client = mock_client

    # 350 ta tovar yaratamiz
    large_product_list = [{"name": f"Tovar {i}", "code_1C": f"C_{i}"} for i in range(350)]

    res = client.products.upsert(large_product_list)
    assert res["status"] is True
    assert res["result"]["completed"] == 350

    # 2 ta so'rov bo'lishi kerak: 1-so'rovda 250 ta, 2-so'rovda 100 ta
    assert len(requests_received) == 2
    assert len(requests_received[0]["data"]["products"]) == 250
    assert len(requests_received[1]["data"]["products"]) == 100


def test_paginator_engine():
    """Paginator barcha sahifalarni avtomatik aylanib chiqishi."""
    pages = {
        1: ([{"id": 1}, {"id": 2}], 1, 2),  # items, page, total_pages
        2: ([{"id": 3}], 2, 2),
    }

    def mock_fetcher(page: int, limit: int):
        from salesdoc.models.common import PaginationMeta
        items, p, total_p = pages.get(page, ([], page, 2))
        meta = PaginationMeta(limit=2, total=3, page=p)
        return items, meta

    paginator = Paginator(mock_fetcher, page_size=2)
    collected = list(paginator.iter_all())
    assert len(collected) == 3
    assert collected == [{"id": 1}, {"id": 2}, {"id": 3}]


def test_photos_service():
    """PhotosService orqali rasm olish va yuklash testlari."""
    def handler(request: httpx.Request) -> httpx.Response:
        import json
        body = json.loads(request.read().decode("utf-8"))
        method = body.get("method")
        if method == "getPhoto":
            return httpx.Response(
                200,
                json={"status": True, "result": {"photos": [{"photo": "base64_img_data"}]}},
            )
        if method == "setPhoto":
            return httpx.Response(
                200,
                json={"status": True, "result": {"completed": 1, "error": 0}},
            )
        return httpx.Response(200, json={"status": True, "result": {}})

    mock_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = SalesDocClient(base_url="https://demo.salesdoc.io", token="t", user_id="u")
    client.transport._client = mock_client

    photos = client.photos.get_photos(product_id="p1")
    assert len(photos) == 1
    assert photos[0]["photo"] == "base64_img_data"

    res = client.photos.upload_photo(product_id="p1", photo_base64="some_base64")
    assert res["status"] is True
