"""SalesDoc Stock, Warehouse & Movement DTO Models.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field

from .common import BaseSalesDocModel


class WarehouseDTO(BaseSalesDocModel):
    """Ombor (Sklad)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str
    status: Optional[int] = 1


class StockDTO(BaseSalesDocModel):
    """Mahsulot ombor qoldig'i."""
    warehouse_id: Optional[str] = None
    warehouse_code_1c: Optional[str] = Field(default=None, alias="warehouse_code_1C")
    product_id: Optional[str] = None
    product_code_1c: Optional[str] = Field(default=None, alias="product_code_1C")
    qty: float
    reserve: Optional[float] = 0.0

    def to_api_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {"qty": self.qty}
        if self.warehouse_id:
            d["warehouse_id"] = self.warehouse_id
        if self.warehouse_code_1c:
            d["warehouse_code_1C"] = self.warehouse_code_1c
        if self.product_id:
            d["product_id"] = self.product_id
        if self.product_code_1c:
            d["product_code_1C"] = self.product_code_1c
        return d


class MovementItemDTO(BaseSalesDocModel):
    """Omborlararo ko'chirishdagi tovar pozitsiyasi."""
    product_id: Optional[str] = None
    product_code_1c: Optional[str] = Field(default=None, alias="product_code_1C")
    qty: float


class MovementDTO(BaseSalesDocModel):
    """Omborlararo harakat (Peremeshcheniye)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    doc_date: Optional[str] = None
    from_warehouse_id: Optional[str] = None
    to_warehouse_id: Optional[str] = None
    items: List[MovementItemDTO] = Field(default_factory=list)
