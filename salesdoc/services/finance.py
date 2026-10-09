"""SalesDoc Finance, Payments & Balances Service.
"""
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple, Union

from ..models.common import PaginationMeta, PeriodFilter, SortFilter
from ..models.finance import BalanceDTO, PaymentDTO
from ..pagination import Paginator
from .base import BaseService


class FinanceService(BaseService):
    """Moliya, to'lovlar, mijozlar balansi va qarzdorliklar servisi."""

    def get_payments(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[PaymentDTO], PaginationMeta]:
        """To'lovlar ro'yxatini olish (getPayment)."""
        return self._post_get(
            method="getPayment",
            result_key="payments",
            model_cls=PaymentDTO,
            page=page,
            limit=limit,
            period=period.to_params() if period else None,
            sort=sort.to_params() if sort else None,
            filial_id=filial_id,
        )

    def iter_payments(
        self,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        page_size: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Iterator[PaymentDTO]:
        """Barcha to'lovlarni generator orqali o'qish."""
        def fetcher(page: int, limit: int) -> Tuple[List[PaymentDTO], PaginationMeta]:
            return self.get_payments(page=page, limit=limit, period=period, sort=sort, filial_id=filial_id)

        return Paginator(fetcher, page_size=page_size).iter_all()

    def set_payment(
        self,
        payments: Sequence[Union[PaymentDTO, Dict[str, Any]]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """To'lov(lar)ni kiritish (setPayment, avtomatik chunking)."""
        raw_items: List[Dict[str, Any]] = []
        for p in payments:
            if isinstance(p, PaymentDTO):
                raw_items.append(p.to_api_dict())
            else:
                raw_items.append(p)

        return self._batch_set(
            method="setPayment",
            group_key="payments",
            items=raw_items,
            filial_id=filial_id,
        )

    def get_balances(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[BalanceDTO], PaginationMeta]:
        """Mijozlar balanslarini olish (getBalance)."""
        return self._post_get(
            method="getBalance",
            result_key="balances",
            model_cls=BalanceDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def iter_balances(
        self,
        page_size: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Iterator[BalanceDTO]:
        """Barcha mijoz balanslarini generator orqali o'qish."""
        def fetcher(page: int, limit: int) -> Tuple[List[BalanceDTO], PaginationMeta]:
            return self.get_balances(page=page, limit=limit, filial_id=filial_id)

        return Paginator(fetcher, page_size=page_size).iter_all()

    def set_current_balance(
        self,
        balances: Sequence[Union[BalanceDTO, Dict[str, Any]]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Joriy balanslarni yangilash (setCurrentBalance, avtomatik chunking)."""
        raw_items: List[Dict[str, Any]] = []
        for b in balances:
            if isinstance(b, BalanceDTO):
                raw_items.append(b.model_dump(by_alias=True, exclude_none=True))
            else:
                raw_items.append(b)

        return self._batch_set(
            method="setCurrentBalance",
            group_key="balances",
            items=raw_items,
            filial_id=filial_id,
        )
