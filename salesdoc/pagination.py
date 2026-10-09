"""SalesDoc Auto-Pagination Engine.

Katta hajmdagi ma'lumotlarni sahifama-sahifa o'qib, Python Generator
sifatida birma-bir qaytaruvchi yordamchi sinf.
"""
from typing import Any, Callable, Dict, Generic, Iterator, List, Optional, Tuple, Type, TypeVar
from .models.common import PaginationMeta

T = TypeVar("T")


class Paginator(Generic[T]):
    """GET metodlari uchun avtomatik sahifalovchi generator."""

    def __init__(
        self,
        fetcher: Callable[[int, int], Tuple[List[T], PaginationMeta]],
        page_size: int = 1000,
        start_page: int = 1,
    ) -> None:
        self.fetcher = fetcher
        self.page_size = page_size
        self.start_page = start_page

    def iter_all(self) -> Iterator[T]:
        """Barcha sahifalarni ketma-ket yuklab, elementlarni birma-bir chiqarib beradi."""
        current_page = self.start_page
        while True:
            items, meta = self.fetcher(current_page, self.page_size)
            if not items:
                break

            for item in items:
                yield item

            if not meta.has_next or current_page >= meta.total_pages:
                break

            current_page += 1

    def fetch_page(self, page: int) -> Tuple[List[T], PaginationMeta]:
        """Faqatgina ma'lum bir sahifani yuklab beradi."""
        return self.fetcher(page, self.page_size)
