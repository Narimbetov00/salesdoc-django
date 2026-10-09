"""SalesDoc Python SDK.

Professional client library for SalesDoc API V2.
"""
from .client import SalesDocClient
from .exceptions import (
    AuthenticationError,
    MethodAccessDeniedError,
    MethodNotFoundError,
    NetworkError,
    RateLimitExceededError,
    RecordLimitExceededError,
    SalesDocError,
    ServerUnavailableError,
    TimeWindowRestrictedError,
    ValidationError,
)
from .models import (
    BalanceDTO,
    ClientCategoryDTO,
    ClientDTO,
    MovementDTO,
    OrderDefectDTO,
    OrderDTO,
    OrderItemDTO,
    PaginationMeta,
    PaymentDTO,
    PeriodFilter,
    PriceDTO,
    ProductCategoryDTO,
    ProductDTO,
    SortFilter,
    StockDTO,
    TerritoryDTO,
    UnitDTO,
    WarehouseDTO,
)

__version__ = "0.1.0"

__all__ = [
    "SalesDocClient",
    "SalesDocError",
    "AuthenticationError",
    "ValidationError",
    "MethodNotFoundError",
    "MethodAccessDeniedError",
    "RecordLimitExceededError",
    "RateLimitExceededError",
    "ServerUnavailableError",
    "NetworkError",
    "TimeWindowRestrictedError",
    "PaginationMeta",
    "PeriodFilter",
    "SortFilter",
    "ProductDTO",
    "ProductCategoryDTO",
    "PriceDTO",
    "UnitDTO",
    "ClientDTO",
    "ClientCategoryDTO",
    "TerritoryDTO",
    "OrderDTO",
    "OrderItemDTO",
    "OrderDefectDTO",
    "WarehouseDTO",
    "StockDTO",
    "MovementDTO",
    "PaymentDTO",
    "BalanceDTO",
]
