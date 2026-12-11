"""Errors the SDK raises. All of them derive from :class:`CentoculusError`."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx


class CentoculusError(Exception):
    """Base class of every error of the SDK."""


class ConnectionError(CentoculusError):  # noqa: A001 - shadows the builtin on purpose inside the package namespace
    """The request never got an answer (network failure, DNS, timeout)."""


class APIError(CentoculusError):
    """The API answered with an error status."""

    def __init__(self, message: str, *, status: int, body: Any, headers: httpx.Headers) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.body = body
        self.headers = headers

    @property
    def request_id(self) -> Optional[str]:
        """Request id of the answer, for support requests."""
        value: Optional[str] = self.headers.get("x-request-id")
        return value


class AuthenticationError(APIError):
    """401: the token is missing, wrong or revoked."""


class PlanLimitError(APIError):
    """402: the plan does not include this."""


class PermissionDeniedError(APIError):
    """403: the token lacks the scope, or the account may not do this."""


class NotFoundError(APIError):
    """404: no such resource, or not visible to this account."""


class ValidationError(APIError):
    """422: the input was refused; :attr:`errors` lists the messages per field."""

    @property
    def errors(self) -> Dict[str, List[str]]:
        if isinstance(self.body, dict) and isinstance(self.body.get("errors"), dict):
            errors: Dict[str, List[str]] = self.body["errors"]
            return errors
        return {}


class RateLimitError(APIError):
    """429: too many requests; retried automatically before this is raised."""

    @property
    def retry_after(self) -> Optional[float]:
        value = self.headers.get("retry-after")
        try:
            return float(value) if value is not None else None
        except ValueError:
            return None


class ServerError(APIError):
    """5xx: a fault on the server; retried automatically before this is raised."""


def error_for(response: httpx.Response) -> APIError:
    try:
        body: Any = response.json()
    except ValueError:
        body = response.text
    message = body.get("message") if isinstance(body, dict) and body.get("message") else f"Centoculus API answered {response.status_code}"
    status = response.status_code
    kind: type[APIError]
    if status == 401:
        kind = AuthenticationError
    elif status == 402:
        kind = PlanLimitError
    elif status == 403:
        kind = PermissionDeniedError
    elif status == 404:
        kind = NotFoundError
    elif status == 422:
        kind = ValidationError
    elif status == 429:
        kind = RateLimitError
    elif status >= 500:
        kind = ServerError
    else:
        kind = APIError
    return kind(str(message), status=status, body=body, headers=response.headers)
