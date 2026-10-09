"""SalesDoc Authentication, Token Storage & Distributed Locking.

Token boshqaruvi va taqsimlangan muhitda (Celery / Gunicorn)
sessiyani sinxronlashtirish mexanizmi.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
import time
from typing import Optional


@dataclass
class AuthToken:
    """SalesDoc autentifikatsiya ma'lumotlari."""
    token: str
    user_id: str


class BaseTokenStorage(ABC):
    """Tokenni saqlash va olish uchun abstrakt baza sinfi."""

    @abstractmethod
    def get(self, key: str) -> Optional[AuthToken]:
        """Keshdan token va user_id ni olish."""
        pass

    @abstractmethod
    def set(self, key: str, auth_token: AuthToken, ttl_seconds: int = 86400 * 25) -> None:
        """Token va user_id ni keshga yozish (standart 25 kunga)."""
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        """Keshdagi tokenni o'chirish."""
        pass

    def acquire_lock(self, lock_key: str, timeout: int = 15) -> bool:
        """Taqsimlangan qulflash (distributed lock) olish. Standart: True."""
        return True

    def release_lock(self, lock_key: str) -> None:
        """Qulflashni bo'shatish."""
        pass


class MemoryTokenStorage(BaseTokenStorage):
    """Standart Python lokal xotirasida (dict) saqlovchi storage."""

    def __init__(self) -> None:
        self._storage: dict[str, AuthToken] = {}
        self._locks: dict[str, float] = {}

    def get(self, key: str) -> Optional[AuthToken]:
        return self._storage.get(key)

    def set(self, key: str, auth_token: AuthToken, ttl_seconds: int = 86400 * 25) -> None:
        self._storage[key] = auth_token

    def delete(self, key: str) -> None:
        self._storage.pop(key, None)

    def acquire_lock(self, lock_key: str, timeout: int = 15) -> bool:
        now = time.time()
        expiry = self._locks.get(lock_key, 0)
        if expiry > now:
            return False
        self._locks[lock_key] = now + timeout
        return True

    def release_lock(self, lock_key: str) -> None:
        self._locks.pop(lock_key, None)
