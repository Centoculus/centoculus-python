"""Pages of list endpoints (Laravel paginator)."""
from __future__ import annotations

from typing import Any, Callable, Dict, Generic, Iterator, List, Optional, TypeVar

T = TypeVar("T")


class Page(Generic[T]):
    """One page of a list, with the way to the next one. Iterating it walks all following pages."""

    def __init__(self, data: List[T], meta: Dict[str, Any], fetch: Callable[[int], "Page[T]"]) -> None:
        self.data = data
        self.meta = meta
        self._fetch = fetch

    @property
    def current_page(self) -> int:
        return int(self.meta.get("current_page", 1))

    @property
    def last_page(self) -> int:
        return int(self.meta.get("last_page", 1))

    @property
    def total(self) -> int:
        return int(self.meta.get("total", len(self.data)))

    @property
    def has_more(self) -> bool:
        return self.current_page < self.last_page

    def next_page(self) -> Optional["Page[T]"]:
        """The next page, or None on the last one."""
        return self._fetch(self.current_page + 1) if self.has_more else None

    def __iter__(self) -> Iterator[T]:
        page: Optional[Page[T]] = self
        while page is not None:
            yield from page.data
            page = page.next_page()

    def __repr__(self) -> str:
        return f"<Page {self.current_page}/{self.last_page} items={len(self.data)} total={self.total}>"
