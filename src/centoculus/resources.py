"""Resource groups of the client: monitors, servers, status pages, incidents, channels, deployments."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Iterator, List, Optional, cast
from urllib.parse import quote

from ._pagination import Page
from .models import (
    DeploymentResource,
    IncidentDetail,
    IncidentResource,
    Location,
    MonitorResource,
    NotificationChannelResource,
    ServerResource,
    StatusPageNotice,
    StatusPageResource,
)

if TYPE_CHECKING:
    from ._client import Centoculus


def _id(value: Any) -> str:
    return quote(str(value), safe="")


def _clean(values: Dict[str, Any]) -> Dict[str, Any]:
    return {key: value for key, value in values.items() if value is not None}


class _Resource:
    def __init__(self, client: "Centoculus") -> None:
        self._client = client


class Monitors(_Resource):
    """Monitors: websites, APIs, ports, DNS, certificates, heartbeats …"""

    def list(self, **params: Any) -> Page[MonitorResource]:
        """One page; filters: status, search, customer_id, per_page, page."""
        return self._client.page("/monitors", params)

    def iterate(self, **params: Any) -> Iterator[MonitorResource]:
        """Every monitor over all pages."""
        return iter(self.list(**params))

    def get(self, monitor_id: str) -> MonitorResource:
        return cast(MonitorResource, self._client.data("GET", f"/monitors/{_id(monitor_id)}"))

    def create(self, *, name: str, type: str, target: Optional[str] = None, **fields: Any) -> MonitorResource:  # noqa: A002 - API field name
        """Creates a monitor; further fields: interval_seconds, locations, options, group_id, customer_id …"""
        body = _clean({"name": name, "type": type, "target": target, **fields})
        return cast(MonitorResource, self._client.data("POST", "/monitors", json=body))

    def update(self, monitor_id: str, **fields: Any) -> MonitorResource:
        return cast(MonitorResource, self._client.data("PUT", f"/monitors/{_id(monitor_id)}", json=fields))

    def delete(self, monitor_id: str) -> None:
        self._client.request("DELETE", f"/monitors/{_id(monitor_id)}")

    def pause(self, monitor_id: str, *, duration: Optional[str] = None) -> MonitorResource:
        """Pauses checks and alerts; duration "1h", "2h", "4h", "24h" or "manual" (until resumed)."""
        return cast(MonitorResource, self._client.data("POST", f"/monitors/{_id(monitor_id)}/pause", json=_clean({"duration": duration})))

    def resume(self, monitor_id: str) -> MonitorResource:
        return cast(MonitorResource, self._client.data("POST", f"/monitors/{_id(monitor_id)}/resume", json={}))


class Servers(_Resource):
    """Servers watched by the Centoculus agent."""

    def list(self, **params: Any) -> Page[ServerResource]:
        return self._client.page("/servers", params)

    def iterate(self, **params: Any) -> Iterator[ServerResource]:
        return iter(self.list(**params))

    def get(self, server_id: str) -> ServerResource:
        return cast(ServerResource, self._client.data("GET", f"/servers/{_id(server_id)}"))

    def create(self, *, name: str, **fields: Any) -> ServerResource:
        """Registers a server; the answer carries the agent's install command."""
        return cast(ServerResource, self._client.data("POST", "/servers", json=_clean({"name": name, **fields})))

    def update(self, server_id: str, **fields: Any) -> ServerResource:
        return cast(ServerResource, self._client.data("PUT", f"/servers/{_id(server_id)}", json=fields))

    def delete(self, server_id: str) -> None:
        self._client.request("DELETE", f"/servers/{_id(server_id)}")

    def pause(self, server_id: str, *, duration: Optional[str] = None) -> ServerResource:
        return cast(ServerResource, self._client.data("POST", f"/servers/{_id(server_id)}/pause", json=_clean({"duration": duration})))

    def resume(self, server_id: str) -> ServerResource:
        return cast(ServerResource, self._client.data("POST", f"/servers/{_id(server_id)}/resume", json={}))


class StatusPageNotices(_Resource):
    """Notices on a status page: planned maintenance, information, incident reports."""

    def create(self, status_page_id: int, *, kind: str, title: str, starts_at: str, body: Optional[str] = None, ends_at: Optional[str] = None) -> StatusPageNotice:
        payload = _clean({"kind": kind, "title": title, "body": body, "starts_at": starts_at, "ends_at": ends_at})
        return cast(StatusPageNotice, self._client.data("POST", f"/status-pages/{_id(status_page_id)}/notices", json=payload))

    def update(self, status_page_id: int, notice_id: int, **fields: Any) -> StatusPageNotice:
        return cast(StatusPageNotice, self._client.data("PUT", f"/status-pages/{_id(status_page_id)}/notices/{_id(notice_id)}", json=fields))

    def delete(self, status_page_id: int, notice_id: int) -> None:
        self._client.request("DELETE", f"/status-pages/{_id(status_page_id)}/notices/{_id(notice_id)}")


class StatusPages(_Resource):
    """Public status pages."""

    def __init__(self, client: "Centoculus") -> None:
        super().__init__(client)
        self.notices = StatusPageNotices(client)

    def list(self, **params: Any) -> Page[StatusPageResource]:
        return self._client.page("/status-pages", params)

    def iterate(self, **params: Any) -> Iterator[StatusPageResource]:
        return iter(self.list(**params))

    def get(self, status_page_id: int) -> StatusPageResource:
        return cast(StatusPageResource, self._client.data("GET", f"/status-pages/{_id(status_page_id)}"))

    def create(self, *, slug: str, title: str, **fields: Any) -> StatusPageResource:
        return cast(StatusPageResource, self._client.data("POST", "/status-pages", json=_clean({"slug": slug, "title": title, **fields})))

    def update(self, status_page_id: int, **fields: Any) -> StatusPageResource:
        return cast(StatusPageResource, self._client.data("PUT", f"/status-pages/{_id(status_page_id)}", json=fields))

    def delete(self, status_page_id: int) -> None:
        self._client.request("DELETE", f"/status-pages/{_id(status_page_id)}")


class Incidents(_Resource):
    """Incidents: outages and warnings of monitors and servers (read-only)."""

    def list(self, **params: Any) -> Page[IncidentResource]:
        """Filters: monitor_id, server_id, subject, status, open, outage, from, to, customer_id, per_page."""
        return self._client.page("/incidents", params)

    def iterate(self, **params: Any) -> Iterator[IncidentResource]:
        return iter(self.list(**params))

    def get(self, incident_id: int) -> IncidentDetail:
        """One incident with timeline, probable cause and the deploys shortly before it began."""
        return cast(IncidentDetail, self._client.data("GET", f"/incidents/{_id(incident_id)}"))


class NotificationChannels(_Resource):
    """Where alerts go: e-mail, Slack, Teams, Telegram, webhooks, SMS …"""

    def list(self, **params: Any) -> Page[NotificationChannelResource]:
        return self._client.page("/notification-channels", params)

    def iterate(self, **params: Any) -> Iterator[NotificationChannelResource]:
        return iter(self.list(**params))

    def get(self, channel_id: int) -> NotificationChannelResource:
        return cast(NotificationChannelResource, self._client.data("GET", f"/notification-channels/{_id(channel_id)}"))

    def create(self, *, type: str, name: str, config: Dict[str, Any], **fields: Any) -> NotificationChannelResource:  # noqa: A002 - API field name
        body = _clean({"type": type, "name": name, "config": config, **fields})
        return cast(NotificationChannelResource, self._client.data("POST", "/notification-channels", json=body))

    def update(self, channel_id: int, **fields: Any) -> NotificationChannelResource:
        return cast(NotificationChannelResource, self._client.data("PUT", f"/notification-channels/{_id(channel_id)}", json=fields))

    def delete(self, channel_id: int) -> None:
        self._client.request("DELETE", f"/notification-channels/{_id(channel_id)}")

    def test(self, channel_id: int, *, event: Optional[str] = None) -> Any:
        """Sends a test message through the channel."""
        return self._client.request("POST", f"/notification-channels/{_id(channel_id)}/test", json=_clean({"event": event}))


class Deployments(_Resource):
    """Deploy markers: incidents that begin shortly after show "Deploy v2.4.1 at 14:02"."""

    def list(self, **params: Any) -> Page[DeploymentResource]:
        """Filters: monitor_id, server_id, with_general, service, environment, from, to, customer_id, per_page."""
        return self._client.page("/deployments", params)

    def iterate(self, **params: Any) -> Iterator[DeploymentResource]:
        return iter(self.list(**params))

    def get(self, deployment_id: str) -> DeploymentResource:
        return cast(DeploymentResource, self._client.data("GET", f"/deployments/{_id(deployment_id)}"))

    def create(
        self,
        *,
        version: str,
        service: Optional[str] = None,
        environment: Optional[str] = None,
        commit: Optional[str] = None,
        url: Optional[str] = None,
        description: Optional[str] = None,
        deployed_at: Optional[str] = None,
        monitor_id: Optional[str] = None,
        server_id: Optional[str] = None,
        customer_id: Optional[int] = None,
    ) -> DeploymentResource:
        """Reports a deploy. Only ``version`` is required."""
        body = _clean({
            "version": version, "service": service, "environment": environment, "commit": commit, "url": url,
            "description": description, "deployed_at": deployed_at, "monitor_id": monitor_id, "server_id": server_id,
            "customer_id": customer_id,
        })
        return cast(DeploymentResource, self._client.data("POST", "/deployments", json=body))

    def delete(self, deployment_id: str) -> None:
        self._client.request("DELETE", f"/deployments/{_id(deployment_id)}")


class Catalog(_Resource):
    """What can be chosen: check locations and monitor types."""

    def locations(self) -> List[Location]:
        return cast(List[Location], self._client.data("GET", "/locations"))

    def check_types(self) -> Dict[str, Any]:
        return cast(Dict[str, Any], self._client.data("GET", "/check-types"))
