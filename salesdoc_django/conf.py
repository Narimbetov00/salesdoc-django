"""SalesDoc Django Settings Configuration Wrapper."""
from typing import Any, Dict
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class SalesDocSettings:
    """settings.py dagi SALESDOC konfiguratsiyasini boshqaruvchi va tekshiruvchi sinf."""

    DEFAULT_SETTINGS: Dict[str, Any] = {
        "BASE_URL": None,
        "LOGIN": None,
        "PASSWORD": None,
        "TOKEN": None,
        "USER_ID": None,
        "FILIAL_ID": "0",
        "TIMEOUT": 30.0,
        "MAX_RETRIES": 3,
        "RATE_LIMIT_ENABLED": True,
        "DRY_RUN": False,
        "CACHE_ALIAS": "default",
    }

    @property
    def _raw_settings(self) -> Dict[str, Any]:
        if not settings.configured:
            return {}
        return getattr(settings, "SALESDOC", {})

    def get(self, key: str, default: Any = None) -> Any:
        return self._raw_settings.get(key, self.DEFAULT_SETTINGS.get(key, default))

    @property
    def base_url(self) -> str:
        url = self.get("BASE_URL")
        if not url:
            raise ImproperlyConfigured("settings.py da 'SALESDOC[\"BASE_URL\"]' ko'rsatilishi shart.")
        return url

    @property
    def login(self) -> str:
        return self.get("LOGIN")

    @property
    def password(self) -> str:
        return self.get("PASSWORD")

    @property
    def token(self) -> str:
        return self.get("TOKEN")

    @property
    def user_id(self) -> str:
        return self.get("USER_ID")

    @property
    def filial_id(self) -> str:
        return str(self.get("FILIAL_ID", "0"))

    @property
    def timeout(self) -> float:
        return float(self.get("TIMEOUT", 30.0))

    @property
    def max_retries(self) -> int:
        return int(self.get("MAX_RETRIES", 3))

    @property
    def rate_limit_enabled(self) -> bool:
        return bool(self.get("RATE_LIMIT_ENABLED", True))

    @property
    def dry_run(self) -> bool:
        return bool(self.get("DRY_RUN", False))

    @property
    def cache_alias(self) -> str:
        return str(self.get("CACHE_ALIAS", "default"))


salesdoc_settings = SalesDocSettings()
