"""SalesDoc Products, Categories, Prices & Units Service.
"""
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple, Union

from ..models.common import PaginationMeta, PeriodFilter, SortFilter
from ..models.products import PriceDTO, ProductCategoryDTO, ProductDTO, UnitDTO
from ..pagination import Paginator
from .base import BaseService


class ProductsService(BaseService):
    """Mahsulotlar, kategoriyalar, narxlar va o'lchov birliklari bilan ishlash servisi."""

    def list(
        self,
        page: int = 1,
        limit: int = 1000,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[ProductDTO], PaginationMeta]:
        """Tovarlar ro'yxatini sahifa bo'yicha olish (getProduct)."""
        return self._post_get(
            method="getProduct",
            result_key="products",
            model_cls=ProductDTO,
            page=page,
            limit=limit,
            period=period.to_params() if period else None,
            sort=sort.to_params() if sort else None,
            filial_id=filial_id,
        )

    def iter_all(
        self,
        period: Optional[PeriodFilter] = None,
        sort: Optional[SortFilter] = None,
        page_size: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Iterator[ProductDTO]:
        """Barcha tovarlarni avtomatik paginatsiya bilan aylanib chiquvchi generator."""
        def fetcher(page: int, limit: int) -> Tuple[List[ProductDTO], PaginationMeta]:
            return self.list(page=page, limit=limit, period=period, sort=sort, filial_id=filial_id)

        return Paginator(fetcher, page_size=page_size).iter_all()

    def get_categories(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[ProductCategoryDTO], PaginationMeta]:
        """Tovar kategoriyalari ro'yxatini olish (getProductCategory)."""
        return self._post_get(
            method="getProductCategory",
            result_key="categories",
            model_cls=ProductCategoryDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def get_units(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[UnitDTO], PaginationMeta]:
        """O'lchov birliklari ro'yxatini olish (getUnit)."""
        return self._post_get(
            method="getUnit",
            result_key="units",
            model_cls=UnitDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def get_prices(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[PriceDTO], PaginationMeta]:
        """Narxlar ro'yxatini olish (getPrice)."""
        return self._post_get(
            method="getPrice",
            result_key="prices",
            model_cls=PriceDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def upsert(
        self,
        products: Sequence[Union[ProductDTO, Dict[str, Any]]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tovarlarni yaratish yoki yangilash (setProduct, avtomatik 250 tadan chunking)."""
        raw_items: List[Dict[str, Any]] = []
        for p in products:
            if isinstance(p, ProductDTO):
                raw_items.append(p.model_dump(by_alias=True, exclude_none=True))
            else:
                raw_items.append(p)

        return self._batch_set(
            method="setProduct",
            group_key="products",
            items=raw_items,
            filial_id=filial_id,
        )

    def set_prices(
        self,
        prices: Sequence[Union[PriceDTO, Dict[str, Any]]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tovarlarning narxlarini o'rnatish (setPrice, avtomatik chunking)."""
        raw_items: List[Dict[str, Any]] = []
        for p in prices:
            if isinstance(p, PriceDTO):
                raw_items.append(p.model_dump(by_alias=True, exclude_none=True))
            else:
                raw_items.append(p)

        return self._batch_set(
            method="setPrice",
            group_key="prices",
            items=raw_items,
            filial_id=filial_id,
        )
