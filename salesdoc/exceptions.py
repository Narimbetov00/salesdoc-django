"""SalesDoc API V2 Exceptions Hierarchy.

Har bir API xatoligi uchun aniq va tushunarli Python Exception sinflari.
"""
from typing import Any, Optional


class SalesDocError(Exception):
    """Barcha SalesDoc xatolarining asosiy sinfi."""

    def __init__(
        self,
        message: str,
        code: Optional[int] = None,
        raw_response: Optional[Any] = None,
        details: Optional[Any] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.raw_response = raw_response
        self.details = details

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(code={self.code}, message={self.message!r})"


class AuthenticationError(SalesDocError):
    """401: Noto'g'ri login/parol yoki eskirgan/yaroqsiz token."""
    pass


class ValidationError(SalesDocError):
    """400: Yuborilgan ma'lumotlar noto'g'ri yoki majburiy maydonlar to'ldirilmagan."""
    pass


class MethodNotFoundError(SalesDocError):
    """402: API da bunday metod mavjud emas."""
    pass


class MethodAccessDeniedError(SalesDocError):
    """403: Server sozlamalarida ushbu metodga ruxsat berilmagan."""
    pass


class RecordLimitExceededError(SalesDocError):
    """407: Bitta SET so'rovida ruxsat etilgan limitdan (standart 250 ta) ortiq yozuv uzatilgan."""
    pass


class RateLimitExceededError(SalesDocError):
    """429: API so'rovlar limiti oshib ketdi. Muayyan vaqtdan so'ng qayta urinish lozim."""

    def __init__(
        self,
        message: str,
        retry_after: Optional[float] = None,
        raw_response: Optional[Any] = None,
    ) -> None:
        super().__init__(message=message, code=429, raw_response=raw_response)
        self.retry_after = retry_after


class ServerUnavailableError(SalesDocError):
    """5xx: SalesDoc serverida ichki xatolik yuz berdi."""
    pass


class NetworkError(SalesDocError):
    """Tarmoq uzilishi, timeout yoki ulanishdagi xatoliklar."""
    pass


class TimeWindowRestrictedError(SalesDocError):
    """Metod faqat ma'lum vaqt oralig'ida (masalan getStoreLog 20:00-07:00) ishlaydi."""
    pass
