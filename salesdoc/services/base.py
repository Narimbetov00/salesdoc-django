"""SalesDoc Base Service.

Barcha resurs servislari uchun asosiy sinf.
So'rovlarni shakllantirish, paginatsiya va 250 tadan bo'laklash (batch chunking) mantiqi.
"""
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Type, TypeVar
from ..models.common import PaginationMeta
from ..transport import SalesDocTransport
from ..utils import chunk_list

T = TypeVar("T")


class BaseService:
    """Resurs servislari uchun baza sinfi."""

    def __init__(self, transport: SalesDocTransport) -> None:
        self._transport = transport

    def _post_get(
        self,
        method: str,
        result_key: str,
        model_cls: Type[T],
        page: int = 1,
        limit: int = 1000,
        period: Optional[Dict[str, Any]] = None,
        sort: Optional[Dict[str, Any]] = None,
        extra_filter: Optional[Dict[str, Any]] = None,
        filial_id: Optional[str] = None,
    ) -> Tuple[List[T], PaginationMeta]:
        """GET metodlarini chaqirish va natijani DTO obyektlariga o'girish."""
        params: Dict[str, Any] = {
            "page": page,
            "limit": limit,
        }
        if period:
            params["period"] = period
        if sort:
            params["sort"] = sort
        if extra_filter:
            params["filter"] = extra_filter

        raw = self._transport.execute(method=method, params=params, filial_id=filial_id)
        result_data = raw.get("result", {})
        items_raw = result_data.get(result_key)
        if items_raw is None:
            # Fallback for singular vs plural (e.g. payment vs payments, balance vs balances)
            items_raw = result_data.get(result_key.rstrip("s"), [])

        items: List[T] = []
        for item_dict in items_raw:
            if isinstance(item_dict, dict):
                items.append(model_cls.model_validate(item_dict))

        raw_pagination = raw.get("pagination", {})
        meta = PaginationMeta(
            limit=raw_pagination.get("limit", limit),
            total=raw_pagination.get("total", len(items)),
            page=raw_pagination.get("page", page),
        )
        return items, meta

    def _post_set(
        self,
        method: str,
        data: Dict[str, Any],
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Bitta SET operatsiyasini bajarish."""
        return self._transport.execute(method=method, data=data, filial_id=filial_id)

    def _batch_set(
        self,
        method: str,
        group_key: str,
        items: Sequence[Dict[str, Any]],
        filial_id: Optional[str] = None,
        chunk_size: int = 250,
    ) -> Dict[str, Any]:
        """Katta ro'yxatni 250 tadan bo'laklab (SalesDoc 407 cheklovidan qochib) ketma-ket yuborish."""
        total_completed = 0
        total_error = 0
        all_results: List[Any] = []

        for chunk in chunk_list(items, chunk_size=chunk_size):
            payload_data = {group_key: chunk}
            res = self._transport.execute(method=method, data=payload_data, filial_id=filial_id)
            res_result = res.get("result", {})
            total_completed += res_result.get("completed", len(chunk))
            total_error += res_result.get("error", 0)

            chunk_data = res_result.get("data", {}).get(group_key, [])
            all_results.extend(chunk_data)

        return {
            "status": True,
            "result": {
                "completed": total_completed,
                "error": total_error,
                "data": {group_key: all_results},
            },
        }
