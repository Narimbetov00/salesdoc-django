"""SalesDoc Orders & Defects Service.
"""
from typing import Any, Dict, Iterator, List, Optional, Tuple, Union

from ..exceptions import ValidationError
from ..models.common import PaginationMeta, PeriodFilter, SortFilter
from ..models.orders import OrderDefectDTO, OrderDTO
from ..pagination import Paginator
from .base import BaseService


class OrdersService(BaseService):
    """Buyurtmalar, statuslar va vozvratlar (brak/defektlar) bilan ishlash servisi."""

    def list(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        include: Optional[str] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[OrderDTO], PaginationMeta]:
        """Buyurtmalar ro'yxatini olish (getOrder)."""
        extra_filter = {"include": include} if include else None
        return self._post_get(
            method="getOrder",
            result_key="orders",
            model_cls=OrderDTO,
            page=page,
            limit=limit,
            period=period.to_params() if period else None,
            sort=sort.to_params() if sort else None,
            extra_filter=extra_filter,
            filial_id=filial_id,
        )

    def iter_all(
        self,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        include: Optional[str] = None,
        page_size: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Iterator[OrderDTO]:
        """Barcha buyurtmalarni avtomatik paginatsiya bilan o'qish."""
        def fetcher(page: int, limit: int) -> Tuple[List[OrderDTO], PaginationMeta]:
            return self.list(page=page, limit=limit, period=period, sort=sort, include=include, filial_id=filial_id)

        return Paginator(fetcher, page_size=page_size).iter_all()

    def create(
        self,
        order: Union[OrderDTO, Dict[str, Any]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Yangi buyurtma yaratish yoki mavjudini yangilash (setOrder).

        Yuborishdan oldin majburiy maydonlar tekshiriladi (Pre-flight validation).
        """
        payload = order.to_api_dict() if isinstance(order, OrderDTO) else order

        # Pre-flight tekshiruvlar
        if not payload.get("client_id") and not payload.get("client_code_1C"):
            raise ValidationError("Buyurtmada mijoz identifikatori (client_id yoki client_code_1C) ko'rsatilishi shart.")

        items = payload.get("items", [])
        if not items:
            raise ValidationError("Buyurtmada kamida 1 dona tovar pozitsiyasi (items) bo'lishi shart.")

        for idx, item in enumerate(items):
            qty = item.get("qty", 0)
            price = item.get("price", 0)
            if qty <= 0:
                raise ValidationError(f"Buyurtmadagi #{idx + 1} tovar miqdori (qty) musbat bo'lishi shart.")
            if price < 0:
                raise ValidationError(f"Buyurtmadagi #{idx + 1} tovar narxi (price) manfiy bo'lishi mumkin emas.")

        return self._post_set(
            method="setOrder",
            data={"orders": [payload]},
            filial_id=filial_id,
        )

    def set_status(
        self,
        order_id: Optional[str] = None,
        order_code_1c: Optional[str] = None,
        status: int = 1,
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Buyurtma holatini yangilash (setStatus)."""
        data_item: Dict[str, Any] = {"status": status}
        if order_id:
            data_item["SD_id"] = order_id
        if order_code_1c:
            data_item["code_1C"] = order_code_1c

        return self._post_set(
            method="setStatus",
            data={"orders": [data_item]},
            filial_id=filial_id,
        )

    def set_code(
        self,
        sd_id: str,
        code_1c: str,
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Buyurtmaga 1C/ERP tizimidagi tashqi kodni biriktirish (setCode)."""
        return self._post_set(
            method="setCode",
            data={"orders": [{"SD_id": sd_id, "code_1C": code_1c}]},
            filial_id=filial_id,
        )

    def get_defects(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[OrderDefectDTO], PaginationMeta]:
        """Qaytarilgan tovarlar (vozvratlar) ro'yxatini olish (getOrderDefect)."""
        return self._post_get(
            method="getOrderDefect",
            result_key="defects",
            model_cls=OrderDefectDTO,
            page=page,
            limit=limit,
            period=period.to_params() if period else None,
            filial_id=filial_id,
        )

    def get_replaces(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Almashtirilgan tovarlar ro'yxatini olish (getOrderReplace)."""
        params: Dict[str, Any] = {"page": page, "limit": limit}
        if period:
            params["period"] = period.to_params()

        raw = self._transport.execute(method="getOrderReplace", params=params, filial_id=filial_id)
        items = raw.get("result", {}).get("replaces", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def sync_order(
        self,
        order_sync_data: Dict[str, Any],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Buyurtmani to'liq sinxron qilish (syncOrder)."""
        return self._post_set(
            method="syncOrder",
            data={"orders": [order_sync_data]},
            filial_id=filial_id,
        )
