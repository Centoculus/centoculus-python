"""Typed shapes of the API answers and request bodies.

Generated from openapi/centoculus.json by scripts/generate.py. Do not edit by hand.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TypedDict, Union

BillingMode = Literal["subscription", "prepaid"]
InterventionKind = Literal["quick", "human"]
InterventionStatus = Literal["awaiting_payment", "requested", "in_progress", "done", "cancelled"]
MonitorStatus = Literal["pending", "up", "degraded", "down", "paused"]
NotificationChannelType = Literal["email", "telegram", "webhook", "push", "slack", "teams", "discord", "google_chat", "mattermost", "pushover", "sms", "voice"]
NotificationEvent = Literal["down", "escalated", "recovered", "paused", "server_down", "server_service", "server_disk", "server_disk_inodes", "server_disk_readonly", "server_cpu", "server_load", "server_memory", "server_swap", "server_reboot", "server_clock", "server_files", "server_system", "fix_started", "fix_question", "fix_progress", "fix_done", "fix_closed", "slow", "pagespeed"]
UserRole = Literal["platform_admin", "tenant_admin", "customer_admin", "customer_user"]


class ArrangementResource(TypedDict, total=False):
    """ArrangementResource"""

    groups: str


class DeploymentResource(TypedDict, total=False):
    """DeploymentResource"""

    id: str
    customer_id: int
    monitor_id: Optional[str]
    server_id: Optional[str]
    service: Optional[str]
    version: str
    environment: Optional[str]
    commit: Optional[str]
    url: Optional[str]
    description: Optional[str]
    deployed_at: str
    created_at: Optional[str]


class IncidentResourceMuted(TypedDict, total=False):
    """Muted by the customer (#124): since when, until when (null: until it is resolved) and by whom; null when it is not."""

    at: Optional[str]
    until: Optional[str]
    by: Optional[str]


class IncidentResourceFix(TypedDict, total=False):
    """The fix that worked on it, for the course "detected → quick fix started → fixed"."""

    id: str
    public_number: str
    kind: str
    status: str
    outcome: str
    started_at: str
    completed_at: str
    result: str
    minutes: str
    covers: str


class IncidentResourceFailureChangesItem(TypedDict, total=False):
    """IncidentResourceFailureChangesItem"""

    at: str
    cause: str
    text: Optional[str]


class IncidentResource(TypedDict, total=False):
    """IncidentResource"""

    id: int
    monitor_id: Optional[str]
    monitor_name: Optional[str]
    server_id: Optional[str]
    subject_type: Literal["server", "monitor"]
    problem: Optional[str]
    started_at: str
    resolved_at: Optional[str]
    duration_seconds: Optional[int]
    severity: str
    cause: Optional[str]
    summary: str
    advice: Optional[str]
    alert_number: Optional[int]
    alert_more: str
    notice: bool
    outage: bool
    alert_label: Optional[str]
    alert_link: Optional[str]
    affected_locations: List[str]
    ip_family: Optional[str]
    muted: Optional[IncidentResourceMuted]
    fix: Optional[IncidentResourceFix]
    failure_reason: Optional[str]
    failure_changes: List[IncidentResourceFailureChangesItem]
    turned_away: bool


class MonitorResource(TypedDict, total=False):
    """A monitor. Lists with lean=1 return only id, name, type, target, status and the pause fields."""

    id: str
    customer_id: int
    name: str
    type: Literal["http", "ping", "tcp", "dns", "ssl", "heartbeat", "maildns", "mailflow", "ssh", "ftp", "smtp", "imap", "pop3", "ntp", "blacklist", "service_status"]
    type_name: str
    target: Optional[str]
    interval_seconds: Optional[int]
    options: Optional[Dict[str, Any]]
    location_codes: Optional[List[str]]
    primary_location: Optional[str]
    confirm_locations: Optional[int]
    confirm_checks: Optional[int]
    status: Literal["pending", "up", "degraded", "down", "paused"]
    is_paused: bool
    paused_until: Optional[str]
    paused_by_plan: bool
    failure_reason: Optional[str]
    last_checked_at: Optional[str]
    group_id: Optional[int]


class NotificationChannelRequestConfig(TypedDict, total=False):
    """NotificationChannelRequestConfig"""

    email: str
    chat_id: str
    url: str
    user_key: str
    app_token: str
    number: Optional[str]
    phone: Optional[Literal["sms", "voice"]]


class NotificationChannelRequestOnCall(TypedDict, total=False):
    """Duty times (#145): alerts outside wait until the next duty begins, like quiet hours."""

    days: List[int]
    start: str
    end: str
    timezone: str


class NotificationChannelRequestQuietHours(TypedDict, total=False):
    """NotificationChannelRequestQuietHours"""

    start: str
    end: str
    timezone: str


class NotificationChannelRequest(TypedDict, total=False):
    """Create (POST) or update (PATCH) a notification channel."""

    customer_id: int
    type: NotificationChannelType
    name: str
    config: NotificationChannelRequestConfig
    is_recipient: bool
    on_call: NotificationChannelRequestOnCall
    quiet_hours: NotificationChannelRequestQuietHours
    escalation_delay_minutes: int
    events: Optional[List[NotificationEvent]]
    notify_recovery: bool
    is_active: bool
    monitor_ids: List[str]
    server_ids: List[str]


class NotificationChannelResourceDevices(TypedDict, total=False):
    """Push: whose devices it reaches and how many there are."""

    user: Optional[str]
    browsers: int
    apps: int


class NotificationChannelResourcePhone(TypedDict, total=False):
    """SMS and calls: whether the number is confirmed, else the code and the number to call (#phone check)."""

    number: str
    verified: bool
    code: Optional[str]
    expires_at: Optional[str]
    check_number: str
    opted_out: str


class NotificationChannelResourceRecipient(TypedDict, total=False):
    """A person without a login (#145): invited, confirmed or unsubscribed; who added him and when."""

    status: Optional[str]
    invited_by: Optional[str]
    invited_at: Optional[str]
    confirmed_at: Optional[str]
    unsubscribed_at: Optional[str]
    can_resend: bool


class NotificationChannelResource(TypedDict, total=False):
    """NotificationChannelResource"""

    id: int
    customer_id: int
    type: NotificationChannelType
    name: str
    config: str
    quiet_hours: Optional[List[Any]]
    on_call: Optional[List[Any]]
    escalation_delay_minutes: int
    events: List[str]
    all_events: bool
    notify_recovery: bool
    is_active: bool
    confirmed: bool
    devices: Optional[NotificationChannelResourceDevices]
    phone: Optional[NotificationChannelResourcePhone]
    recipient: Optional[NotificationChannelResourceRecipient]
    monitor_ids: List[str]
    server_ids: List[Any]
    muted_monitor_ids: List[Any]
    muted_server_ids: List[Any]
    created_at: Optional[str]
    updated_at: Optional[str]


class ReceivedMailResource(TypedDict, total=False):
    """ReceivedMailResource"""

    id: int
    received_at: str
    sender: Optional[str]
    subject: Optional[str]
    size: int
    report: Optional[List[Any]]


class ServerEnrollmentResource(TypedDict, total=False):
    """ServerEnrollmentResource"""

    id: str
    customer_id: int
    validity: str
    expires_at: Optional[str]
    last_used_at: Optional[str]
    servers_count: int
    can_show: bool
    install_command: str
    install_command_freebsd: str
    created_at: Optional[str]


class ServerResource(TypedDict, total=False):
    """A server watched by the Centoculus agent."""

    id: str
    customer_id: int
    name: str
    status: str
    is_paused: bool
    paused_until: Optional[str]
    last_seen_at: Optional[str]
    open_incidents: Optional[int]
    group_id: Optional[int]
    created_at: Optional[str]


class StatusPageNotice(TypedDict, total=False):
    """StatusPageNotice"""

    id: int
    status_page_id: int
    kind: str
    title: str
    body: Optional[str]
    starts_at: str
    ends_at: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]


class StatusPageNoticeRequest(TypedDict, total=False):
    """A notice on a status page: planned maintenance, information or an"""

    kind: Literal["maintenance", "info", "incident"]
    title: str
    body: Optional[str]
    starts_at: str
    ends_at: Optional[str]


class StatusPageRequestMonitorsItem(TypedDict, total=False):
    """StatusPageRequestMonitorsItem"""

    id: str
    display_name: Optional[str]
    group: Optional[str]


class StatusPageRequest(TypedDict, total=False):
    """Create (POST) or update (PATCH) a status page."""

    customer_id: int
    slug: str
    title: str
    description: Optional[str]
    logo_url: Optional[str]
    custom_domain: Optional[str]
    is_public: bool
    indexing: bool
    show_branding: bool
    password: Optional[str]
    subscriptions: bool
    paused_by_plan: bool
    monitors: List[StatusPageRequestMonitorsItem]


class StatusPageResourceDomainsSubdomain(TypedDict, total=False):
    """StatusPageResourceDomainsSubdomain"""

    status: str
    message: Any


class StatusPageResourceDomainsCustomProof(TypedDict, total=False):
    """StatusPageResourceDomainsCustomProof"""

    name: str
    value: str


class StatusPageResourceDomainsCustom(TypedDict, total=False):
    """StatusPageResourceDomainsCustom"""

    status: str
    message: Any
    proof: Optional[StatusPageResourceDomainsCustomProof]
    expires_at: Optional[str]


class StatusPageResourceDomainsCustomLost(TypedDict, total=False):
    """An own domain given up: confirmed for another page first (taken) or not confirmed in time (expired)."""

    domain: Optional[str]
    reason: Optional[str]


class StatusPageResourceDomains(TypedDict, total=False):
    """StatusPageResourceDomains"""

    subdomain: Union[str, StatusPageResourceDomainsSubdomain]
    custom: Union[Any, StatusPageResourceDomainsCustom, str]
    custom_lost: Optional[StatusPageResourceDomainsCustomLost]


class StatusPageResourceUrls(TypedDict, total=False):
    """StatusPageResourceUrls"""

    path: str
    subdomain: Optional[str]
    custom: Optional[str]


class StatusPageResourceMonitorsItem(TypedDict, total=False):
    """StatusPageResourceMonitorsItem"""

    id: str
    name: str
    display_name: str
    group: str


class StatusPageResourceNoticesItem(TypedDict, total=False):
    """StatusPageResourceNoticesItem"""

    id: int
    kind: str
    title: str
    body: Optional[str]
    starts_at: str
    ends_at: Optional[str]


class StatusPageResource(TypedDict, total=False):
    """StatusPageResource"""

    id: int
    customer_id: int
    slug: str
    title: str
    description: Optional[str]
    logo_url: Optional[str]
    custom_domain: Optional[str]
    is_public: bool
    indexing: bool
    show_branding: bool
    branding_applies: bool
    has_password: bool
    access_days: Dict[str, Any]
    subscriptions: bool
    subscriber_count: int
    confirmed_subscriber_count: int
    blocked: bool
    paused_by_plan: bool
    domains: StatusPageResourceDomains
    urls: StatusPageResourceUrls
    monitors: List[StatusPageResourceMonitorsItem]
    notices: List[StatusPageResourceNoticesItem]
    created_at: Optional[str]
    updated_at: Optional[str]


class StoreDeploymentRequest(TypedDict, total=False):
    """A deploy marker reported by a pipeline: the version is required, the"""

    version: str
    service: Optional[str]
    environment: Optional[str]
    commit: Optional[str]
    url: Optional[str]
    description: Optional[str]
    deployed_at: Optional[str]
    monitor_id: Optional[str]
    server_id: Optional[str]
    customer_id: Optional[int]


class StoreMonitorRequest(TypedDict, total=False):
    """StoreMonitorRequest"""

    name: str
    type: Literal["http", "ping", "tcp", "dns", "ssl", "heartbeat", "maildns", "mailflow", "ssh", "ftp", "smtp", "imap", "pop3", "ntp", "blacklist", "service_status"]
    target: str
    interval_seconds: int
    locations: Optional[List[str]]
    primary_location: Optional[str]
    confirm_locations: int
    confirm_checks: int
    options: Optional[Dict[str, Any]]
    group_id: Optional[int]
    customer_id: int


class Location(TypedDict, total=False):
    """Location"""

    code: str
    name: str
    country: str
    flag: str
    capabilities: str


class MeNewsletter(TypedDict, total=False):
    """MeNewsletter"""

    available: str
    subscribed: bool
    pending: bool


class MeRepairs(TypedDict, total=False):
    """Folded "Minute balance" in "My account" (web and phone app): what is left, without a call of its own."""

    offered: bool
    minutes: Optional[str]
    account: str


class MePlatform(TypedDict, total=False):
    """MePlatform"""

    status_domain: Optional[str]
    status_path: str
    cname_target: Optional[str]


class MeRealtime(TypedDict, total=False):
    """Live updates over Reverb (null without it: the pages poll)."""

    key: str
    path: str


class MeConnection(TypedDict, total=False):
    """No answer (no network, back from sleep): pauses before the page asks again, and after how long hidden it reloads (#102)."""

    retry: str
    resume_after: str
    quiet_retry_ms: str
    note_after_ms: str
    client_errors: str


class MeCustomersItem(TypedDict, total=False):
    """MeCustomersItem"""

    id: int
    name: str


class MeCreateInItem(TypedDict, total=False):
    """MeCreateInItem"""

    id: int
    name: str


class MeTenantBranding(TypedDict, total=False):
    """MeTenantBranding"""

    platform: str
    wordmark: Optional[str]
    name: Any
    logo_url: Optional[str]
    favicon_url: Optional[str]
    primary_color: Any
    accent_color: Any
    custom_colors: str
    support_email: Any
    support_url: str
    sender_name: str
    sender_email: str
    theme: str


class MeTenantBillingProfile(TypedDict, total=False):
    """For the reminder on the overview (only who manages the billing sees it)."""

    complete: str
    needs_attention: str
    tax_id_invalid: str
    move_to: Optional[str]
    paypal: str


class MeTenant(TypedDict, total=False):
    """MeTenant"""

    slug: str
    name: str
    is_default: bool
    billing_mode: BillingMode
    branding: MeTenantBranding
    billing_profile: Optional[MeTenantBillingProfile]


class MePlanOverLimit(TypedDict, total=False):
    """MePlanOverLimit"""

    monitors: str
    servers: str
    status_pages: str
    ssl_checks: str
    keyword_checks: str
    since: str
    deadline: str
    lines: List[str]


class MePlan(TypedDict, total=False):
    """MePlan"""

    upgrade_url: Union[str, Any, Literal["/app/billing"]]
    over_limit: Optional[MePlanOverLimit]


class MePermissions(TypedDict, total=False):
    """MePermissions"""

    manage_monitors: bool
    manage_channels: bool
    manage_status_pages: bool
    manage_team: bool
    manage_branding: str
    manage_company: str
    manage_billing: str
    view_subscription: str
    manage_balance: str
    manage_customers: str


class Me(TypedDict, total=False):
    """Me"""

    id: int
    name: str
    email: str
    role: UserRole
    role_label: Literal["platform", "owner", "admin", "viewer"]
    locale: str
    timezone: str
    theme: Any
    themes: List[Any]
    theme_chosen: bool
    session_timeout: Optional[int]
    session_timeout_effective: int
    session_timeout_default: int
    session_timeout_options: str
    confirm_fix_messages: bool
    email_verified: bool
    email_bounced: bool
    deletion_requested_at: Optional[str]
    deletion_after_hours: int
    newsletter: MeNewsletter
    two_factor_enabled: bool
    repairs: MeRepairs
    api_docs_url: Optional[str]
    platform: MePlatform
    default_customer_id: Optional[int]
    realtime: Optional[MeRealtime]
    realtime_tenant: Optional[int]
    connection: MeConnection
    customers: List[MeCustomersItem]
    create_in: List[MeCreateInItem]
    create_in_default: Optional[int]
    can_view_any_customer: bool
    tenant: Optional[MeTenant]
    plan: Optional[MePlan]
    must_pay: bool
    permissions: MePermissions


class IncidentDetailMuted(TypedDict, total=False):
    """Muted by the customer (#124): since when, until when (null: until it is resolved) and by whom; null when it is not."""

    at: Optional[str]
    until: Optional[str]
    by: Optional[str]


class IncidentDetailFix(TypedDict, total=False):
    """The fix that worked on it, for the course "detected → quick fix started → fixed"."""

    id: str
    public_number: str
    kind: str
    status: str
    outcome: str
    started_at: str
    completed_at: str
    result: str
    minutes: str
    covers: str


class IncidentDetailFailureChangesItem(TypedDict, total=False):
    """IncidentDetailFailureChangesItem"""

    at: str
    cause: str
    text: Optional[str]


class IncidentDetailTimelineItem(TypedDict, total=False):
    """IncidentDetailTimelineItem"""

    at: Optional[str]
    location: Optional[str]
    event: Literal["location_down", "location_up"]


class IncidentDetail(TypedDict, total=False):
    """IncidentDetail"""

    id: int
    monitor_id: Optional[str]
    monitor_name: Optional[str]
    server_id: Optional[str]
    subject_type: Literal["server", "monitor"]
    problem: Optional[str]
    started_at: str
    resolved_at: Optional[str]
    duration_seconds: Optional[int]
    severity: str
    cause: Optional[str]
    summary: str
    advice: Optional[str]
    alert_number: Optional[int]
    alert_more: str
    notice: bool
    outage: bool
    alert_label: Optional[str]
    alert_link: Optional[str]
    affected_locations: List[str]
    ip_family: Optional[str]
    muted: Optional[IncidentDetailMuted]
    fix: Optional[IncidentDetailFix]
    failure_reason: Optional[str]
    failure_changes: List[IncidentDetailFailureChangesItem]
    turned_away: bool
    monitor_target: Optional[str]
    explanation: str
    can_mute: bool
    deployments: List[DeploymentResource]
    timeline: List[IncidentDetailTimelineItem]


class ServerCreate(TypedDict, total=False):
    """ServerCreate"""

    name: str
    customer_id: int


class MonitorUpdate(TypedDict, total=False):
    """MonitorUpdate"""

    name: str
    target: str
    interval_seconds: int
    locations: Optional[List[str]]
    primary_location: Optional[str]
    confirm_locations: int
    confirm_checks: int
    options: Optional[Dict[str, Any]]
    group_id: Optional[int]
