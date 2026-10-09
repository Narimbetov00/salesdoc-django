"""SalesDoc References & Lookup Data Service.
"""
from typing import Any, Dict, List, Optional, Tuple

from ..models.common import BaseSalesDocModel, PaginationMeta, PeriodFilter
from .base import BaseService


class ReferenceItemDTO(BaseSalesDocModel):
    """Umumiy ma'lumotnoma elementi."""
    cs_id: Optional[str] = None
    sd_id: Optional[str] = None
    code_1c: Optional[str] = None
    name: Optional[str] = None
    status: Optional[int] = 1


class ReferencesService(BaseService):
    """Filiallar, agentlar, brendlar, ekspeditorlar va barcha lookup ma'lumotnomalar servisi."""

    def get_filials(self) -> List[Dict[str, Any]]:
        """Mavjud filiallar ro'yxatini olish (getFilials)."""
        raw = self._transport.execute(method="getFilials")
        return raw.get("result", {}).get("filials", [])

    def get_valyuta_types(self) -> List[Dict[str, Any]]:
        """Valyuta turlari ro'yxatini olish (getValyutaType)."""
        raw = self._transport.execute(method="getValyutaType")
        return raw.get("result", {}).get("valyuta_types", [])

    def get_agents(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Savdo agentlari ro'yxatini olish (getAgent)."""
        raw = self._transport.execute(
            method="getAgent",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("agents", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_expeditors(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Ekspeditorlar ro'yxatini olish (getExpeditor)."""
        raw = self._transport.execute(
            method="getExpeditor",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("expeditors", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_supervisors(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Supervayzerlar ro'yxatini olish (getSupervisor)."""
        raw = self._transport.execute(
            method="getSupervisor",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("supervisors", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_brands(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Brendlar ro'yxatini olish (getBrand)."""
        raw = self._transport.execute(
            method="getBrand",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("brands", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_payment_types(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """To'lov turlari ro'yxatini olish (getPaymentType)."""
        raw = self._transport.execute(
            method="getPaymentType",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("payment_types", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_visits(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Savdo agentlari tashriflari ro'yxatini olish (getVisit)."""
        params: Dict[str, Any] = {"page": page, "limit": limit}
        if period:
            params["period"] = period.to_params()

        raw = self._transport.execute(method="getVisit", params=params, filial_id=filial_id)
        items = raw.get("result", {}).get("visits", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_trade_directions(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Savdo yo'nalishlari ro'yxatini olish (getTradeDirection)."""
        raw = self._transport.execute(
            method="getTradeDirection",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("trade_directions", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_client_channels(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Savdo kanallari ro'yxatini olish (getClientChannel)."""
        raw = self._transport.execute(
            method="getClientChannel",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("client_channels", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta

    def get_client_types(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], PaginationMeta]:
        """Mijoz turlari ro'yxatini olish (getClientType)."""
        raw = self._transport.execute(
            method="getClientType",
            params={"page": page, "limit": limit},
            filial_id=filial_id,
        )
        items = raw.get("result", {}).get("client_types", [])
        pagination = raw.get("pagination", {})
        meta = PaginationMeta(limit=limit, total=pagination.get("total", len(items)), page=page)
        return items, meta
