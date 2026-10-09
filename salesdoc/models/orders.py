"""SalesDoc Order, OrderItem & OrderDefect DTO Models.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field

from .common import BaseSalesDocModel


class OrderItemDTO(BaseSalesDocModel):
    """Buyurtma tarkibidagi tovar (pozitsiya)."""
    product_id: Optional[str] = None
    product_code_1c: Optional[str] = Field(default=None, alias="product_code_1C")
    product_name: Optional[str] = None
    qty: float
    price: float
    total_price: Optional[float] = None
    unit_id: Optional[str] = None
    unit_code_1c: Optional[str] = Field(default=None, alias="unit_code_1C")
    discount: Optional[float] = 0.0

    def to_api_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {
            "qty": self.qty,
            "price": self.price,
        }
        if self.product_id:
            d["product_id"] = self.product_id
        if self.product_code_1c:
            d["product_code_1C"] = self.product_code_1c
        if self.unit_id:
            d["unit_id"] = self.unit_id
        if self.unit_code_1c:
            d["unit_code_1C"] = self.unit_code_1c
        if self.discount:
            d["discount"] = self.discount
        return d


class OrderDTO(BaseSalesDocModel):
    """Buyurtma hujjati."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    doc_date: Optional[str] = None
    delivery_date: Optional[str] = None
    client_id: Optional[str] = None
    client_code_1c: Optional[str] = Field(default=None, alias="client_code_1C")
    agent_id: Optional[str] = None
    agent_code_1c: Optional[str] = Field(default=None, alias="agent_code_1C")
    warehouse_id: Optional[str] = None
    warehouse_code_1c: Optional[str] = Field(default=None, alias="warehouse_code_1C")
    price_type_id: Optional[str] = None
    price_type_code_1c: Optional[str] = Field(default=None, alias="price_type_code_1C")
    payment_type_id: Optional[str] = None
    status: Optional[int] = 0
    total_price: Optional[float] = None
    comment: Optional[str] = None
    items: List[OrderItemDTO] = Field(default_factory=list)
    raw_data: Optional[Dict[str, Any]] = None

    def to_api_dict(self) -> Dict[str, Any]:
        """SalesDoc setOrder talab qiladigan formatga o'girish."""
        res: Dict[str, Any] = {}
        if self.cs_id:
            res["CS_id"] = self.cs_id
        if self.sd_id:
            res["SD_id"] = self.sd_id
        if self.code_1c:
            res["code_1C"] = self.code_1c
        if self.doc_date:
            res["doc_date"] = self.doc_date
        if self.delivery_date:
            res["delivery_date"] = self.delivery_date
        if self.client_id:
            res["client_id"] = self.client_id
        if self.client_code_1c:
            res["client_code_1C"] = self.client_code_1c
        if self.agent_id:
            res["agent_id"] = self.agent_id
        if self.agent_code_1c:
            res["agent_code_1C"] = self.agent_code_1c
        if self.warehouse_id:
            res["warehouse_id"] = self.warehouse_id
        if self.warehouse_code_1c:
            res["warehouse_code_1C"] = self.warehouse_code_1c
        if self.price_type_id:
            res["price_type_id"] = self.price_type_id
        if self.price_type_code_1c:
            res["price_type_code_1C"] = self.price_type_code_1c
        if self.status is not None:
            res["status"] = self.status
        if self.comment:
            res["comment"] = self.comment

        res["items"] = [it.to_api_dict() for it in self.items]
        return res


class OrderDefectDTO(BaseSalesDocModel):
    """Qaytarilgan mahsulot (Vozvrat / Brak)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    order_id: Optional[str] = None
    client_id: Optional[str] = None
    client_code_1c: Optional[str] = Field(default=None, alias="client_code_1C")
    items: List[OrderItemDTO] = Field(default_factory=list)
