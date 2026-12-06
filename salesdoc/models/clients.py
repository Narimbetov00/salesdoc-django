"""SalesDoc Client, Category & Territory DTO Models.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field

from .common import BaseSalesDocModel


class ClientCategoryDTO(BaseSalesDocModel):
    """Mijoz kategoriyasi."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str


class TerritoryDTO(BaseSalesDocModel):
    """Hudud (Territoriya)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str


class ClientDTO(BaseSalesDocModel):
    """Mijoz (Savdo nuqtasi)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    name: str
    address: Optional[str] = None
    phone: Optional[str] = Field(default=None, alias="tel")
    inn: Optional[str] = None
    category_id: Optional[str] = None
    category_code_1c: Optional[str] = Field(default=None, alias="category_code_1C")
    territory_id: Optional[str] = None
    territory_code_1c: Optional[str] = Field(default=None, alias="territory_code_1C")
    agent_id: Optional[str] = None
    agent_code_1c: Optional[str] = Field(default=None, alias="agent_code_1C")
    price_type_id: Optional[str] = None
    balance: Optional[float] = None
    status: Optional[int] = 1
    lat: Optional[float] = None
    lon: Optional[float] = None
    days: Optional[List[int]] = None  # Tashrif kunlari (1-dushanba .. 7-yakshanba)
    raw_data: Optional[Dict[str, Any]] = None
