"""Tests for Django Integration Layer."""
import pytest
from django.conf import settings

# Django konfiguratsiyasini sozlaymiz (agar sozlanmagan bo'lsa)
if not settings.configured:
    settings.configure(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "unique-snowflake",
            }
        },
        SALESDOC={
            "BASE_URL": "https://django-test.salesdoc.io",
            "LOGIN": "django_user",
            "PASSWORD": "django_password",
            "FILIAL_ID": "1",
            "DRY_RUN": True,
        },
        INSTALLED_APPS=[
            "salesdoc_django",
        ],
    )
    import django
    django.setup()

from salesdoc_django.client import get_salesdoc_client
from salesdoc_django.storage import DjangoCacheTokenStorage
from salesdoc.auth import AuthToken


def test_django_cache_token_storage():
    """Django keshiga token yozish va olishni tekshirish."""
    storage = DjangoCacheTokenStorage()
    token_obj = AuthToken(token="django_token_xyz", user_id="user_99")

    storage.set("test_key", token_obj)
    retrieved = storage.get("test_key")

    assert retrieved is not None
    assert retrieved.token == "django_token_xyz"
    assert retrieved.user_id == "user_99"

    storage.delete("test_key")
    assert storage.get("test_key") is None


def test_get_salesdoc_client_from_settings():
    """Django settings'dan avtomatik to'g'ri sozlangan client olinishini tekshirish."""
    client = get_salesdoc_client(force_new=True)
    assert client.transport.base_url == "https://django-test.salesdoc.io"
    assert client.transport.login_user == "django_user"
    assert client.transport.filial_id == "1"
    assert client.transport.dry_run is True
    assert isinstance(client.transport.token_storage, DjangoCacheTokenStorage)
