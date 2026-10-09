"""SalesDoc API Rate Limiting & Time Window Enforcement.

API cheklovlarini lokal darajada nazorat qilish:
- setStock: 5 sek / 5 so'rov
- setCurrentBalance: 5 min (300s) / 3 so'rov
- getStockForDate: 5 min (300s) / 1 so'rov
- getStoreLog: faqat 20:00 - 07:00 oralig'ida
"""
import time
from datetime import datetime
from typing import Dict, List
import threading

from .exceptions import RateLimitExceededError, TimeWindowRestrictedError


class RateLimiter:
    """So'rovlar chastotasini va vaqt oynalarini tekshiruvchi sinf."""

    # Metod nomi -> (maksimal_sorovlar_soni, vaqt_oraligi_sekundda)
    RULES: Dict[str, tuple[int, float]] = {
        "setStock": (5, 5.0),
        "setCurrentBalance": (3, 300.0),
        "getStockForDate": (1, 300.0),
    }

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self._history: Dict[str, List[float]] = {}
        self._lock = threading.Lock()

    def check(self, method: str) -> None:
        """Metod chaqiruvini tekshirish. Agar limit buzilgan bo'lsa xato tashlaydi."""
        if not self.enabled:
            return

        # 1. Vaqt oynasini tekshirish (getStoreLog faqat 20:00 - 07:00 da)
        if method == "getStoreLog":
            current_hour = datetime.now().hour
            # 20:00 dan 07:00 gacha (ya'ni hour >= 20 yoki hour < 7)
            if not (current_hour >= 20 or current_hour < 7):
                raise TimeWindowRestrictedError(
                    f"'{method}' metodi faqat server vaqti bilan 20:00 dan 07:00 gacha mavjud. "
                    f"Joriy soat: {current_hour}:00"
                )

        # 2. Rate limit chastotasini tekshirish
        rule = self.RULES.get(method)
        if not rule:
            return

        max_calls, period_seconds = rule
        now = time.time()

        with self._lock:
            calls = self._history.setdefault(method, [])
            # Eski chaqiruvlarni tozalash
            cutoff = now - period_seconds
            self._history[method] = [t for t in calls if t > cutoff]
            calls = self._history[method]

            if len(calls) >= max_calls:
                oldest_call = calls[0]
                wait_seconds = period_seconds - (now - oldest_call)
                raise RateLimitExceededError(
                    message=(
                        f"Metod '{method}' uchun lokal rate limit oshib ketdi: "
                        f"{period_seconds} sekundda maksimal {max_calls} ta so'rov. "
                        f"Iltimos, {wait_seconds:.1f} sekund kuting."
                    ),
                    retry_after=max(0.1, wait_seconds),
                )

            self._history[method].append(now)
