"""Tests for SalesDoc Transport and Client."""
import json
import httpx
import pytest

from salesdoc.client import SalesDocClient
from salesdoc.exceptions import (
    AuthenticationError,
    MethodNotFoundError,
    RateLimitExceededError,
    RecordLimitExceededError,
    ValidationError,
)


def test_login_and_ping():
    """Login qilish va ping muvaffaqiyatli ishlashini tekshirish."""
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.read().decode("utf-8"))
        if body.get("method") == "login":
            return httpx.Response(
                200,
                json={
                    "status": True,
                    "result": {"userId": "d0_1", "token": "test_token_123"},
                },
            )
        return httpx.Response(200, json={"status": True, "result": {}})

    mock_transport = httpx.MockTransport(handler)
    mock_client = httpx.Client(transport=mock_transport)

    client = SalesDocClient(
        base_url="https://demo.salesdoc.io",
        login="test_user",
        password="secret_password",
    )
    client.transport._client = mock_client

    ping_res = client.ping()
    assert ping_res["status"] is True
    assert ping_res["user_id"] == "d0_1"
    assert ping_res["endpoint"] == "https://demo.salesdoc.io/api/v2"


def test_dry_run_mode():
    """Dry run rejimida SET metodlari tarmoqqa bormasdan simulyatsiya qilinishini tekshirish."""
    client = SalesDocClient(
        base_url="https://demo.salesdoc.io",
        token="existing_token",
        user_id="d0_1",
        dry_run=True,
    )
    res = client.orders.create({
        "client_id": "d0_123",
        "items": [{"product_id": "d0_999", "qty": 5, "price": 1000}],
    })
    assert res["status"] is True
    assert res.get("dry_run") is True


def test_api_error_mapping():
    """API xato kodlari (400, 402, 407) to'g'ri exceptionlarga ajratilishini tekshirish."""
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.read().decode("utf-8"))
        method = body.get("method")
        if method == "login":
            return httpx.Response(
                200,
                json={"status": True, "result": {"userId": "d0_1", "token": "test_token"}},
            )
        if method == "invalidMethod":
            return httpx.Response(
                200,
                json={"status": False, "error": {"code": 402, "message": "Method not found"}},
            )
        if method == "exceededLimit":
            return httpx.Response(
                200,
                json={"status": False, "error": {"code": 407, "message": "Limit error::> limit: 250"}},
            )
        return httpx.Response(
            200,
            json={"status": False, "error": {"code": 400, "message": "Invalid field"}},
        )

    mock_transport = httpx.MockTransport(handler)
    client = SalesDocClient(
        base_url="https://demo.salesdoc.io",
        login="u",
        password="p",
    )
    client.transport._client = httpx.Client(transport=mock_transport)

    with pytest.raises(MethodNotFoundError):
        client.raw_execute("invalidMethod")

    with pytest.raises(RecordLimitExceededError):
        client.raw_execute("exceededLimit")

    with pytest.raises(ValidationError):
        client.raw_execute("unknown")
