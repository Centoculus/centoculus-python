"""The HTTP client: authentication, base address, retries, pagination."""
from __future__ import annotations

import os
import random
import time
from typing import Any, Dict, Mapping, Optional, TypeVar, cast

import httpx

from ._errors import ConnectionError, error_for
from ._pagination import Page
from ._version import __version__
from .models import Me
from .resources import Catalog, Deployments, Incidents, Monitors, NotificationChannels, Servers, StatusPages

DEFAULT_BASE_URL = "https://app.centoculus.com/api/v1"
RETRY_STATUSES = frozenset({408, 425, 429, 500, 502, 503, 504})

T = TypeVar("T")


class Centoculus:
    """Client of the Centoculus API.

    >>> centoculus = Centoculus(token="...")
    >>> centoculus.deployments.create(version="v2.4.1", service="shop")

    ``token`` defaults to ``CENTOCULUS_TOKEN``, ``base_url`` to ``CENTOCULUS_BASE_URL`` or the
    Centoculus cloud. White-label and own domains pass their own address, e.g.
    ``https://monitor.example.com/api/v1``.
    """

    def __init__(
        self,
        token: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        max_retries: int = 3,
        timeout: float = 30.0,
        http_client: Optional[httpx.Client] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        token = token or os.environ.get("CENTOCULUS_TOKEN")
        if not token:
            raise ValueError("Centoculus: no API token. Pass token=... or set CENTOCULUS_TOKEN.")
        self.base_url = (base_url or os.environ.get("CENTOCULUS_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.max_retries = max_retries
        self._headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "User-Agent": f"centoculus-python/{__version__}",
            **(headers or {}),
        }
        self._http = http_client or httpx.Client(timeout=timeout)
        self._owns_http = http_client is None

        self.monitors = Monitors(self)
        self.servers = Servers(self)
        self.status_pages = StatusPages(self)
        self.incidents = Incidents(self)
        self.notification_channels = NotificationChannels(self)
        self.deployments = Deployments(self)
        self.catalog = Catalog(self)

    def me(self) -> Me:
        """The account the token belongs to."""
        return cast(Me, self.data("GET", "/me"))

    def request(self, method: str, path: str, *, params: Optional[Mapping[str, Any]] = None, json: Any = None) -> Any:
        """Sends a request and returns the decoded JSON (None for 204).

        429 and 5xx answers and network failures are retried with exponential backoff, honouring Retry-After.
        """
        query = {key: _query_value(value) for key, value in (params or {}).items() if value is not None}
        attempt = 0
        while True:
            try:
                response = self._http.request(method, self.base_url + path, params=query, json=json, headers=self._headers)
            except httpx.TransportError as error:
                if attempt < self.max_retries:
                    time.sleep(_backoff(attempt, None))
                    attempt += 1
                    continue
                raise ConnectionError(f"Centoculus API not reachable: {error}") from error

            if response.is_success:
                if response.status_code == 204 or not response.content:
                    return None
                return response.json()

            if response.status_code in RETRY_STATUSES and attempt < self.max_retries:
                time.sleep(_backoff(attempt, response.headers.get("retry-after")))
                attempt += 1
                continue

            raise error_for(response)

    def data(self, method: str, path: str, *, params: Optional[Mapping[str, Any]] = None, json: Any = None) -> Any:
        """The "data" member of the answer."""
        answer = self.request(method, path, params=params, json=json)
        return answer.get("data") if isinstance(answer, dict) else answer

    def page(self, path: str, params: Optional[Dict[str, Any]] = None) -> Page[Any]:
        """One page of a list endpoint; the page knows how to fetch the next."""
        params = dict(params or {})
        answer = self.request("GET", path, params=params) or {}
        data = answer.get("data", [])
        meta = answer.get("meta") or {"current_page": 1, "last_page": 1, "total": len(data)}
        return Page(data, meta, lambda number: self.page(path, {**params, "page": number}))

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> "Centoculus":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def _query_value(value: Any) -> Any:
    if isinstance(value, bool):
        return "1" if value else "0"
    return value


def _backoff(attempt: int, retry_after: Optional[str]) -> float:
    if retry_after is not None:
        try:
            return min(max(float(retry_after), 0.0), 60.0)
        except ValueError:
            pass
    base: float = min(0.5 * 2.0**attempt, 8.0)
    return base / 2 + random.random() * base / 2
