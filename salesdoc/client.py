"""SalesDoc API V2 Main Client Facade.

Barcha resurs servislari va transport qatlamiga yagona kirish nuqtasi.
"""
from typing import Any, Dict, Optional

from .auth import BaseTokenStorage
from .services.clients import ClientsService
from .services.finance import FinanceService
from .services.orders import OrdersService
from .services.photos import PhotosService
from .services.products import ProductsService
from .services.references import ReferencesService
from .services.stock import StockService
from .transport import SalesDocTransport


class SalesDocClient:
    """SalesDoc API V2 bilan ishlash uchun professional asosiy mijoz (Facade)."""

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
    ) -> None:
        self.transport = SalesDocTransport(
            base_url=base_url,
            login=login,
            password=password,
            token=token,
            user_id=user_id,
            filial_id=filial_id,
            token_storage=token_storage,
            timeout=timeout,
            max_retries=max_retries,
            rate_limit_enabled=rate_limit_enabled,
            dry_run=dry_run,
        )

        # Resurs servislarini initsializatsiya qilish
        self.products = ProductsService(self.transport)
        self.clients = ClientsService(self.transport)
        self.orders = OrdersService(self.transport)
        self.stock = StockService(self.transport)
        self.finance = FinanceService(self.transport)
        self.references = ReferencesService(self.transport)
        self.photos = PhotosService(self.transport)

    def ping(self) -> Dict[str, Any]:
        """Ulanishni va autentifikatsiya tokenini tekshirish."""
        auth = self.transport.get_auth_token(force_refresh=False)
        return {
            "status": True,
            "user_id": auth.user_id,
            "endpoint": self.transport.endpoint,
            "filial_id": self.transport.filial_id,
        }

    def raw_execute(
        self,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Any] = None,
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Ixtiyoriy SalesDoc RPC metodini bevosita xom ko'rinishda chaqirish."""
        return self.transport.execute(method=method, params=params, data=data, filial_id=filial_id)

    def close(self) -> None:
        """Ulanishlarni yopish."""
        self.transport.close()

    def __enter__(self) -> "SalesDocClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()
