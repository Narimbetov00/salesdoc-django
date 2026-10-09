"""SalesDoc Common DTO Models.

Umumiy modellar: Paginatsiya, davr filtrlari va tartiblash parametrlari.
"""
from typing import Any, Dict, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class BaseSalesDocModel(BaseModel):
    """Barcha SalesDoc DTO modellari uchun asosiy sinf."""

    model_config = ConfigDict(
        populate_by_name=True,
        extra="ignore",
        arbitrary_types_allowed=True,
    )


class PaginationMeta(BaseSalesDocModel):
    """GET so'rovlarining sahifalash metama'lumotlari."""

    limit: int = 1000
    total: int = 0
    page: int = 1

    @property
    def total_pages(self) -> int:
        if self.limit <= 0:
            return 1
        return (self.total + self.limit - 1) // self.limit

    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages


class PeriodFilter(BaseSalesDocModel):
    """Vaqt oralig'i bo'yicha filtr."""

    from_date: Optional[str] = Field(default=None, alias="from")
    to_date: Optional[str] = Field(default=None, alias="to")
    by: Literal["create", "update"] = "update"

    def to_params(self) -> Dict[str, Any]:
        params: Dict[str, Any] = {"by": self.by}
        if self.from_date:
            params["from"] = self.from_date
        if self.to_date:
            params["to"] = self.to_date
        return params


class SortFilter(BaseSalesDocModel):
    """Saralash parametri."""

    by: Literal["create", "update"] = "update"
    order: Literal["ASC", "DESC"] = "DESC"

    def to_params(self) -> Dict[str, Any]:
        return {"by": self.by, "order": self.order}
