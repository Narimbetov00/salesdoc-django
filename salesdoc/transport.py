"""SalesDoc API V2 HTTP Transport Engine.

Barcha RPC so'rovlarini jo'natish, autentifikatsiya, avtomatik retry,
xatoliklarni ajratish va Dry Run rejimini boshqarish.
"""
import logging
import random
import time
from typing import Any, Dict, Optional, Tuple

import httpx

from .auth import AuthToken, BaseTokenStorage, MemoryTokenStorage
from .exceptions import (
    AuthenticationError,
    MethodAccessDeniedError,
    MethodNotFoundError,
    NetworkError,
    RateLimitExceededError,
    RecordLimitExceededError,
    SalesDocError,
    ServerUnavailableError,
    ValidationError,
)
from .rate_limiter import RateLimiter
from .utils import sanitize_for_logging

logger = logging.getLogger("salesdoc")


class SalesDocTransport:
    """SalesDoc API V2 bilan past darajadagi HTTP aloqa boshqaruvchisi."""

    def __init__(
        self,
        base_url: str,
        login: Optional[str] = None,
        password: Optional[str] = None,
        token: Optional[str] = None,
        user_id: Optional[str] = None,
        filial_id: Optional[str] = "0",
        token_storage: Optional[BaseTokenStorage] = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        rate_limit_enabled: bool = True,
        dry_run: bool = False,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        if not self.base_url.endswith("/api/v2"):
            self.endpoint = f"{self.base_url}/api/v2"
        else:
            self.endpoint = self.base_url

        self.login_user = login
        self.password = password
        self.filial_id = filial_id
        self.timeout = timeout
        self.max_retries = max_retries
        self.dry_run = dry_run

        self.token_storage = token_storage or MemoryTokenStorage()
        self.rate_limiter = RateLimiter(enabled=rate_limit_enabled)

        # Agar statik token va user_id berilgan bo'lsa, uni saqlab qo'yamiz
        if token and user_id:
            self._cache_key = f"salesdoc_token_{self.login_user or 'static'}"
            self.token_storage.set(self._cache_key, AuthToken(token=token, user_id=user_id))
        else:
            self._cache_key = f"salesdoc_token_{self.login_user or 'default'}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "application/json",
        }
        self._client = http_client or httpx.Client(timeout=timeout, headers=headers)

    def close(self) -> None:
        """HTTP ulanishlarni yopish."""
        self._client.close()

    def __enter__(self) -> "SalesDocTransport":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def get_auth_token(self, force_refresh: bool = False) -> AuthToken:
        """Keshdan yoki yangi login so'rovi orqali tokenni olish."""
        if not force_refresh:
            cached = self.token_storage.get(self._cache_key)
            if cached:
                return cached

        if not self.login_user or not self.password:
            raise AuthenticationError(
                "Autentifikatsiya uchun login va password (yoki token va user_id) ko'rsatilmagan."
            )

        # Taqsimlangan qulflash (Distributed Lock)
        lock_acquired = self.token_storage.acquire_lock(self._cache_key, timeout=15)
        if not lock_acquired:
            # Agar boshqa worker ayni paytda login qilayotgan bo'lsa, qisqa kutib keshni tekshiramiz
            for _ in range(10):
                time.sleep(0.3)
                cached = self.token_storage.get(self._cache_key)
                if cached:
                    return cached
            # Agar kutib ham bo'lmasa, davom etamiz

        try:
            logger.info("SalesDoc tizimiga login qilinmoqda: login=%s", self.login_user)
            login_payload = {
                "method": "login",
                "auth": {
                    "login": self.login_user,
                    "password": self.password,
                },
            }

            try:
                resp = self._client.post(self.endpoint, json=login_payload)
                resp.raise_for_status()
                data = resp.json()
            except httpx.HTTPError as exc:
                raise NetworkError(f"SalesDoc login so'rovida tarmoq xatosi: {exc}") from exc
            except ValueError as exc:
                raise ValidationError(f"SalesDoc serveridan noto'g'ri JSON qaytdi: {exc}") from exc

            if not data.get("status") or "result" not in data:
                err = data.get("error", {})
                msg = err.get("message", "Noma'lum login xatosi")
                code = err.get("code", 401)
                raise AuthenticationError(message=f"Login muvaffaqiyatsiz: {msg}", code=code, raw_response=data)

            res = data["result"]
            token_str = res.get("token")
            user_id_str = res.get("userId")

            if not token_str or not user_id_str:
                raise AuthenticationError("Login javobida 'token' yoki 'userId' topilmadi", raw_response=data)

            auth_obj = AuthToken(token=token_str, user_id=user_id_str)
            self.token_storage.set(self._cache_key, auth_obj)
            logger.info("SalesDoc yangi token muvaffaqiyatli saqlandi (userId=%s)", user_id_str)
            return auth_obj
        finally:
            if lock_acquired:
                self.token_storage.release_lock(self._cache_key)

    def execute(
        self,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Any] = None,
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """SalesDoc API metodini xavfsiz va qayta urinishlar bilan chaqirish."""
        # 1. Rate limitni tekshirish
        self.rate_limiter.check(method)

        # 2. Dry run rejimi (SET yoki o'zgartiruvchi operatsiyalar uchun)
        if self.dry_run and (method.startswith("set") or method.startswith("sync") or method.startswith("delete")):
            logger.warning("[DRY RUN] So'rov simulyatsiya qilindi: method=%s", method)
            return {
                "status": True,
                "dry_run": True,
                "result": {"completed": 1, "error": 0, "message": "Dry run execution success"},
            }

        effective_filial = filial_id if filial_id is not None else self.filial_id

        # 3. Autentifikatsiya tokeni
        auth_token = self.get_auth_token(force_refresh=False)

        # 4. JSON Body shakllantirish
        payload: Dict[str, Any] = {
            "method": method,
            "auth": {
                "userId": auth_token.user_id,
                "token": auth_token.token,
            },
        }

        # Filial sozlamasi (agar "0" bo'lsa yoki ko'rsatilgan bo'lsa)
        if effective_filial is not None:
            payload["filial"] = {"filial_id": effective_filial}

        if params is not None:
            payload["params"] = params
        if data is not None:
            payload["data"] = data

        return self._send_with_retry(method=method, payload=payload, attempt=1)

    def _send_with_retry(self, method: str, payload: Dict[str, Any], attempt: int) -> Dict[str, Any]:
        """Exponential backoff va auto-reauth bilan so'rovni yuborish."""
        if logger.isEnabledFor(logging.DEBUG):
            logger.debug(
                "SalesDoc so'rov yuborilmoqda: method=%s, attempt=%s, payload=%s",
                method,
                attempt,
                sanitize_for_logging(payload),
            )

        try:
            resp = self._client.post(self.endpoint, json=payload)
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            if attempt <= self.max_retries:
                backoff = (2 ** (attempt - 1)) + random.uniform(0.1, 0.5)
                logger.warning("Tarmoq xatosi (%s). %0.2fs dan so'ng qayta urinilmoqda (%d/%d)...", exc, backoff, attempt, self.max_retries)
                time.sleep(backoff)
                return self._send_with_retry(method, payload, attempt + 1)
            raise NetworkError(f"SalesDoc ulanish xatosi ({self.max_retries} urinishdan so'ng): {exc}") from exc

        # HTTP darajasidagi 5xx yoki 429
        if resp.status_code in (429, 500, 502, 503, 504):
            if attempt <= self.max_retries:
                backoff = (2 ** (attempt - 1)) + random.uniform(0.2, 1.0)
                logger.warning(
                    "HTTP %d qaytdi. %0.2fs kutib qayta urinilmoqda (%d/%d)...",
                    resp.status_code,
                    backoff,
                    attempt,
                    self.max_retries,
                )
                time.sleep(backoff)
                return self._send_with_retry(method, payload, attempt + 1)

        try:
            response_json = resp.json()
        except ValueError as exc:
            raise ValidationError(
                f"SalesDoc serveridan noto'g'ri JSON qaytdi (HTTP {resp.status_code}): {resp.text[:200]}"
            ) from exc

        # SalesDoc JSON javobidagi xatoliklarni tekshirish
        if not response_json.get("status"):
            err_obj = response_json.get("error", {})
            err_code = err_obj.get("code", resp.status_code)
            err_msg = err_obj.get("message", "SalesDoc API xatosi")

            # 401: Token eskirgan bo'lishi mumkin -> 1 marta qayta login qilib urinish
            if err_code == 401 and attempt == 1:
                logger.warning("SalesDoc token yaroqsiz (401). Yangi token olinmoqda va so'rov takrorlanadi...")
                new_token = self.get_auth_token(force_refresh=True)
                payload["auth"]["token"] = new_token.token
                payload["auth"]["userId"] = new_token.user_id
                return self._send_with_retry(method, payload, attempt + 1)

            # 429: API darajasidagi Rate Limit
            if err_code == 429:
                if attempt <= self.max_retries:
                    retry_wait = 2.0 * attempt + random.uniform(0.5, 1.5)
                    logger.warning("Rate limit (429) tushdi. %0.2fs kutib qayta urinilmoqda...", retry_wait)
                    time.sleep(retry_wait)
                    return self._send_with_retry(method, payload, attempt + 1)
                raise RateLimitExceededError(message=err_msg, raw_response=response_json)

            # Xato kodiga mos Exception tashlash
            self._raise_for_error_code(err_code, err_msg, response_json)

        return response_json

    def _raise_for_error_code(self, code: int, message: str, raw_response: Dict[str, Any]) -> None:
        """API xatolik kodiga qarab mos exception sinfini yaratish."""
        details = raw_response.get("error", {}).get("data")
        if code == 400:
            raise ValidationError(message=message, code=code, raw_response=raw_response, details=details)
        elif code == 401:
            raise AuthenticationError(message=message, code=code, raw_response=raw_response, details=details)
        elif code == 402:
            raise MethodNotFoundError(message=message, code=code, raw_response=raw_response, details=details)
        elif code == 403:
            raise MethodAccessDeniedError(message=message, code=code, raw_response=raw_response, details=details)
        elif code == 407:
            raise RecordLimitExceededError(message=message, code=code, raw_response=raw_response, details=details)
        elif code == 429:
            raise RateLimitExceededError(message=message, raw_response=raw_response)
        elif code >= 500:
            raise ServerUnavailableError(message=message, code=code, raw_response=raw_response, details=details)
        else:
            raise SalesDocError(message=message, code=code, raw_response=raw_response, details=details)
