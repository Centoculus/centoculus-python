from __future__ import annotations

import pytest

from centoculus import (
    AuthenticationError,
    Centoculus,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    ValidationError,
)

from .conftest import meta


def test_sends_the_token_and_talks_to_the_cloud_by_default(mock):
    client, recorder = mock([{"body": {"data": {"id": 1, "name": "Ada"}}}])

    assert client.me()["name"] == "Ada"
    request = recorder.requests[0]
    assert str(request.url) == "https://app.centoculus.com/api/v1/me"
    assert request.headers["authorization"] == "Bearer test-token"
    assert request.headers["user-agent"].startswith("centoculus-python/")


def test_uses_an_own_base_url_for_white_label_domains(mock):
    client, recorder = mock([{"body": {"data": []}}], base_url="https://monitor.example.com/api/v1/")

    client.catalog.locations()

    assert str(recorder.requests[0].url) == "https://monitor.example.com/api/v1/locations"


def test_refuses_to_start_without_a_token(monkeypatch):
    monkeypatch.delenv("CENTOCULUS_TOKEN", raising=False)

    with pytest.raises(ValueError, match="no API token"):
        Centoculus()


def test_walks_every_page_of_a_list(mock):
    client, recorder = mock([
        {"body": {"data": [{"id": "a"}, {"id": "b"}], "meta": meta(1, 2, 3)}},
        {"body": {"data": [{"id": "c"}], "meta": meta(2, 2, 3)}},
    ])

    monitors = list(client.monitors.iterate(status="down"))

    assert [monitor["id"] for monitor in monitors] == ["a", "b", "c"]
    assert recorder.requests[1].url.params["page"] == "2"
    assert recorder.requests[1].url.params["status"] == "down"


def test_one_page_knows_whether_more_follow(mock):
    client, _ = mock([{"body": {"data": [{"id": 1}], "meta": meta(1, 1, 1)}}])

    page = client.incidents.list(open=True)

    assert not page.has_more
    assert page.next_page() is None
    assert page.total == 1


def test_maps_error_answers_to_error_classes(mock):
    client, _ = mock([
        {"status": 401, "body": {"message": "Unauthenticated."}},
        {"status": 403, "body": {"message": "This API token lacks the scope deployments:write."}},
        {"status": 404, "body": {"message": "Not found."}},
        {"status": 422, "body": {"message": "The version field is required.", "errors": {"version": ["The version field is required."]}}},
    ])

    with pytest.raises(AuthenticationError):
        client.me()
    with pytest.raises(PermissionDeniedError, match="deployments:write"):
        client.deployments.create(version="1")
    with pytest.raises(NotFoundError):
        client.monitors.get("nope")
    with pytest.raises(ValidationError) as failure:
        client.deployments.create(version="")
    assert failure.value.errors == {"version": ["The version field is required."]}
    assert failure.value.status == 422


def test_retries_429_and_5xx_before_giving_up(mock):
    client, recorder = mock([
        {"status": 429, "body": {}, "headers": {"retry-after": "0"}},
        {"status": 503, "body": {}, "headers": {"retry-after": "0"}},
        {"status": 201, "body": {"data": {"id": "d-1", "version": "v1"}}},
    ])

    assert client.deployments.create(version="v1")["id"] == "d-1"
    assert len(recorder.requests) == 3


def test_raises_after_the_last_retry(mock):
    client, recorder = mock(lambda request: {"status": 500, "body": {"message": "Boom"}, "headers": {"retry-after": "0"}}, max_retries=1)
    with pytest.raises(ServerError, match="Boom"):
        client.monitors.list()
    assert len(recorder.requests) == 2

    limited, _ = mock(lambda request: {"status": 429, "body": {}, "headers": {"retry-after": "0"}}, max_retries=0)
    with pytest.raises(RateLimitError) as failure:
        limited.monitors.list()
    assert failure.value.retry_after == 0


def test_covers_the_resources(mock):
    client, recorder = mock(lambda request: {"status": 204 if request.method == "DELETE" else 200, "body": {"data": {"id": "x"}}})

    client.monitors.create(name="Shop", type="http", target="https://shop.example.com", interval_seconds=60)
    client.monitors.pause("m-1", duration="1h")
    client.monitors.resume("m-1")
    client.monitors.delete("m-1")
    client.servers.create(name="web1")
    client.status_pages.notices.create(5, kind="maintenance", title="DB upgrade", starts_at="2026-12-12T10:00:00Z")
    client.notification_channels.create(type="email", name="Ops", config={"email": "ops@example.com"})
    client.notification_channels.test(3)
    client.deployments.list(monitor_id="m-1", with_general=True)
    client.deployments.create(version="v2.4.1", service="shop", commit="abc")

    assert [f"{request.method} {request.url.path}{'?' + request.url.query.decode() if request.url.query else ''}" for request in recorder.requests] == [
        "POST /api/v1/monitors",
        "POST /api/v1/monitors/m-1/pause",
        "POST /api/v1/monitors/m-1/resume",
        "DELETE /api/v1/monitors/m-1",
        "POST /api/v1/servers",
        "POST /api/v1/status-pages/5/notices",
        "POST /api/v1/notification-channels",
        "POST /api/v1/notification-channels/3/test",
        "GET /api/v1/deployments?monitor_id=m-1&with_general=1",
        "POST /api/v1/deployments",
    ]
    assert recorder.body(0) == {"name": "Shop", "type": "http", "target": "https://shop.example.com", "interval_seconds": 60}
    assert recorder.body(9) == {"version": "v2.4.1", "service": "shop", "commit": "abc"}
