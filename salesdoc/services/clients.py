"""SalesDoc Clients & Categories Service.
"""
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple, Union

from ..models.clients import ClientCategoryDTO, ClientDTO
from ..models.common import PaginationMeta, PeriodFilter, SortFilter
from ..pagination import Paginator
from .base import BaseService


class ClientsService(BaseService):
    """Mijozlar (savdo nuqtalari) va ularning kategoriyalari bilan ishlash servisi."""

    def list(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        include: Optional[str] = None,  # "all" | "sd" | "1c"
        filial_id: Optional[str] = None,
    ) -> Tuple[List[ClientDTO], PaginationMeta]:
        """Mijozlar ro'yxatini sahifa bo'yicha olish (getClient)."""
        extra_filter = {"include": include} if include else None
        return self._post_get(
            method="getClient",
            result_key="clients",
            model_cls=ClientDTO,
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
    ) -> Iterator[ClientDTO]:
        """Barcha mijozlarni avtomatik paginatsiya bilan aylanuvchi generator."""
        def fetcher(page: int, limit: int) -> Tuple[List[ClientDTO], PaginationMeta]:
            return self.list(page=page, limit=limit, period=period, sort=sort, include=include, filial_id=filial_id)

        return Paginator(fetcher, page_size=page_size).iter_all()

    def get_categories(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[ClientCategoryDTO], PaginationMeta]:
        """Mijoz kategoriyalari ro'yxatini olish (getClientCategory)."""
        return self._post_get(
            method="getClientCategory",
            result_key="categories",
            model_cls=ClientCategoryDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def upsert(
        self,
        clients: Sequence[Union[ClientDTO, Dict[str, Any]]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Mijozlarni yaratish yoki yangilash (setClient, avtomatik 250 tadan chunking)."""
        raw_items: List[Dict[str, Any]] = []
        for c in clients:
            if isinstance(c, ClientDTO):
                raw_items.append(c.model_dump(by_alias=True, exclude_none=True))
            else:
                raw_items.append(c)

        return self._batch_set(
            method="setClient",
            group_key="clients",
            items=raw_items,
            filial_id=filial_id,
        )
