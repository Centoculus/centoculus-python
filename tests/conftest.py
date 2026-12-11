from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Union

import httpx
import pytest

from centoculus import Centoculus

Reply = Dict[str, Any]


class Recorder:
    """An httpx transport that answers from a queue (or a handler) and records every request."""

    def __init__(self, replies: Union[List[Reply], Callable[[httpx.Request], Reply]]) -> None:
        self.replies = replies
        self.requests: List[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        reply = self.replies(request) if callable(self.replies) else self.replies.pop(0)
        status = reply.get("status", 200)
        content = b"" if status == 204 else json.dumps(reply.get("body", {})).encode()
        return httpx.Response(status, content=content, headers={"content-type": "application/json", **reply.get("headers", {})})

    def body(self, index: int) -> Any:
        return json.loads(self.requests[index].content or b"null")


@pytest.fixture
def mock() -> Callable[..., tuple]:
    def make(replies: Union[List[Reply], Callable[[httpx.Request], Reply]], base_url: Optional[str] = None, max_retries: int = 2) -> tuple:
        recorder = Recorder(replies)
        client = Centoculus("test-token", base_url=base_url, max_retries=max_retries, http_client=httpx.Client(transport=httpx.MockTransport(recorder)))
        return client, recorder

    return make


def meta(page: int, last: int, total: int) -> Dict[str, int]:
    return {"current_page": page, "last_page": last, "per_page": 2, "total": total}
