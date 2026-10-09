"""SalesDoc Product, Category, Price & Unit DTO Models.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field

from .common import BaseSalesDocModel


class ProductCategoryDTO(BaseSalesDocModel):
    """Mahsulot kategoriyasi."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str
    parent_id: Optional[str] = None
    status: Optional[int] = 1


class UnitDTO(BaseSalesDocModel):
    """O'lchov birligi."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str
    rate: Optional[float] = 1.0


class PriceDTO(BaseSalesDocModel):
    """Mahsulot narxi."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    product_id: Optional[str] = None
    product_code_1c: Optional[str] = Field(default=None, alias="product_code_1C")
    price_type_id: Optional[str] = None
    price_type_code_1c: Optional[str] = Field(default=None, alias="price_type_code_1C")
    price: float


class ProductDTO(BaseSalesDocModel):
    """Mahsulot (Tovar)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str
    article: Optional[str] = None
    barcode: Optional[str] = None
    category_id: Optional[str] = None
    category_code_1c: Optional[str] = Field(default=None, alias="category_code_1C")
    sub_category_id: Optional[str] = None
    group_id: Optional[str] = None
    brand_id: Optional[str] = None
    unit_id: Optional[str] = None
    unit_code_1c: Optional[str] = Field(default=None, alias="unit_code_1C")
    weight: Optional[float] = None
    volume: Optional[float] = None
    rate_nds: Optional[float] = None
    status: Optional[int] = 1
    prices: Optional[List[PriceDTO]] = None
    raw_data: Optional[Dict[str, Any]] = None
