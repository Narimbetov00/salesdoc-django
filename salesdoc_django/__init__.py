"""SalesDoc Django Integration Package."""
from .client import get_salesdoc_client
from .storage import DjangoCacheTokenStorage

default_app_config = "salesdoc_django.apps.SalesDocConfig"

__all__ = [
    "get_salesdoc_client",
    "DjangoCacheTokenStorage",
]
