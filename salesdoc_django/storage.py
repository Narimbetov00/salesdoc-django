"""SalesDoc Django Cache Token Storage with Distributed Locking.

Django kesh mexanizmi (Redis, Memcached yoki Database Cache) orqali
barcha Gunicorn/Celery workerlar uchun umumiy tokenni va bir vaqtning o'zida
faqat bitta login bo'lishini ta'minlovchi (distributed lock) storage.
"""
from typing import Optional
from django.core.cache import caches

from salesdoc.auth import AuthToken, BaseTokenStorage
from .conf import salesdoc_settings


class DjangoCacheTokenStorage(BaseTokenStorage):
    """Django Cache orqali SalesDoc tokenini taqsimlangan muhitda saqlovchi storage."""

    def __init__(self, cache_alias: Optional[str] = None) -> None:
        self.cache_alias = cache_alias or salesdoc_settings.cache_alias

    @property
    def _cache(self):
        return caches[self.cache_alias]

    def get(self, key: str) -> Optional[AuthToken]:
        data = self._cache.get(key)
        if isinstance(data, dict):
            token = data.get("token")
            user_id = data.get("user_id")
            if token and user_id:
                return AuthToken(token=token, user_id=user_id)
        return None

    def set(self, key: str, auth_token: AuthToken, ttl_seconds: int = 86400 * 25) -> None:
        data = {
            "token": auth_token.token,
            "user_id": auth_token.user_id,
        }
        self._cache.set(key, data, timeout=ttl_seconds)

    def delete(self, key: str) -> None:
        self._cache.delete(key)

    def acquire_lock(self, lock_key: str, timeout: int = 15) -> bool:
        """Atomar tarzda qulflash: bir vaqtda faqat bitta worker login qila oladi."""
        # Django cache.add mavjud bo'lmagandagina yozadi va True qaytaradi
        return self._cache.add(f"lock_{lock_key}", "1", timeout=timeout)

    def release_lock(self, lock_key: str) -> None:
        """Qulfni bo'shatish."""
        self._cache.delete(f"lock_{lock_key}")
