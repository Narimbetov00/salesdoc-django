"""SalesDoc Stock & Warehouses Service.
"""
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple, Union

from ..models.common import PaginationMeta
from ..models.stock import MovementDTO, StockDTO, WarehouseDTO
from ..pagination import Paginator
from .base import BaseService


class StockService(BaseService):
    """Omborlar, qoldiqlar va ombor harakatlari bilan ishlash servisi."""

    def get_warehouses(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[WarehouseDTO], PaginationMeta]:
        """Omborlar ro'yxatini olish (getWarehouse)."""
        return self._post_get(
            method="getWarehouse",
            result_key="warehouses",
            model_cls=WarehouseDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def get_defect_warehouses(
        self,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[WarehouseDTO], PaginationMeta]:
        """Vozvrat/brak omborlari ro'yxatini olish (getDefectWarehouse)."""
        return self._post_get(
            method="getDefectWarehouse",
            result_key="warehouses",
            model_cls=WarehouseDTO,
            page=page,
            limit=limit,
            filial_id=filial_id,
        )

    def get_stock(
        self,
        warehouse_id: Optional[str] = None,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[StockDTO], PaginationMeta]:
        """Joriy qoldiqlarni olish (getStock)."""
        extra_filter = {"warehouse_id": warehouse_id} if warehouse_id else None
        return self._post_get(
            method="getStock",
            result_key="stock",
            model_cls=StockDTO,
            page=page,
            limit=limit,
            extra_filter=extra_filter,
            filial_id=filial_id,
        )

    def iter_stock(
        self,
        warehouse_id: Optional[str] = None,
        page_size: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Iterator[StockDTO]:
        """Barcha qoldiqlarni generator orqali o'qish."""
        def fetcher(page: int, limit: int) -> Tuple[List[StockDTO], PaginationMeta]:
            return self.get_stock(warehouse_id=warehouse_id, page=page, limit=limit, filial_id=filial_id)

        return Paginator(fetcher, page_size=page_size).iter_all()

    def get_stock_for_date(
        self,
        date: str,
        warehouse_id: Optional[str] = None,
        page: int = 1,
        limit: int = 1000,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[StockDTO], PaginationMeta]:
        """Belgilangan sana bo'yicha qoldiqlarni olish (getStockForDate)."""
        extra_filter: Dict[str, Any] = {"date": date}
        if warehouse_id:
            extra_filter["warehouse_id"] = warehouse_id

        return self._post_get(
            method="getStockForDate",
            result_key="stock",
            model_cls=StockDTO,
            page=page,
            limit=limit,
            extra_filter=extra_filter,
            filial_id=filial_id,
        )

    def set_stock(
        self,
        stocks: Sequence[Union[StockDTO, Dict[str, Any]]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Ombor qoldiqlarini o'rnatish/inventarizatsiya (setStock, avtomatik 250 tadan chunking)."""
        raw_items: List[Dict[str, Any]] = []
        for s in stocks:
            if isinstance(s, StockDTO):
                raw_items.append(s.to_api_dict())
            else:
                raw_items.append(s)

        return self._batch_set(
            method="setStock",
            group_key="stock",
            items=raw_items,
            filial_id=filial_id,
        )

    def set_purchase(
        self,
        purchase_data: Dict[str, Any],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tovarlarni omborga kirim qilish (setPurchase)."""
        return self._post_set(
            method="setPurchase",
            data={"purchases": [purchase_data]},
            filial_id=filial_id,
        )

    def set_excretion(
        self,
        excretion_data: Dict[str, Any],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tovarlarni hisobdan chiqarish / spisaniye (setExcretion)."""
        return self._post_set(
            method="setExcretion",
            data={"excretions": [excretion_data]},
            filial_id=filial_id,
        )

    def set_movement(
        self,
        movement: Union[MovementDTO, Dict[str, Any]],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Omborlararo tovar ko'chirish (setMovement)."""
        data = movement.model_dump(by_alias=True, exclude_none=True) if isinstance(movement, MovementDTO) else movement
        return self._post_set(
            method="setMovement",
            data={"movements": [data]},
            filial_id=filial_id,
        )

    def set_movement_between_filial(
        self,
        movement_data: Dict[str, Any],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Filiallararo tovar ko'chirish (setMovementBetweenFilial)."""
        return self._post_set(
            method="setMovementBetweenFilial",
            data={"movements": [movement_data]},
            filial_id=filial_id,
        )
