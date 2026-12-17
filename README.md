# Centoculus SDK for Python

Official client for the [Centoculus](https://centoculus.com) monitoring API: monitors, servers,
status pages, incidents, notification channels and deploy markers. Built on `httpx`, typed
(`TypedDict` models generated from the OpenAPI document), Python 3.10+.

```sh
pip install centoculus
```

## Quick start

Create an API token in the app under **My account → API tokens** with the scopes you need
(for example `deployments:write` for a CI pipeline).

```python
from centoculus import Centoculus

centoculus = Centoculus(token="...")  # or set CENTOCULUS_TOKEN

# Report a deploy: incidents that begin shortly after show "Deploy v2.4.1 at 14:02".
centoculus.deployments.create(version="v2.4.1", service="shop", environment="production", commit="a1b2c3d")

# Create a monitor
monitor = centoculus.monitors.create(name="Shop", type="http", target="https://shop.example.com", interval_seconds=60)

# Every monitor over all pages
for item in centoculus.monitors.iterate(status="down"):
    print(item["name"], item["status"])

# Pause during maintenance, then resume
centoculus.monitors.pause(monitor["id"], duration="1h")
centoculus.monitors.resume(monitor["id"])

# Announce planned maintenance on a status page
centoculus.status_pages.notices.create(12, kind="maintenance", title="Database upgrade", starts_at="2026-12-20T02:00:00Z")
```

### Own domain (white label)

```python
centoculus = Centoculus(token="...", base_url="https://monitor.example.com/api/v1")
```

`CENTOCULUS_BASE_URL` is read from the environment when `base_url` is left out.

### Resources

| Attribute | Methods |
| --- | --- |
| `monitors` | `list`, `iterate`, `get`, `create`, `update`, `delete`, `pause`, `resume` |
| `servers` | `list`, `iterate`, `get`, `create`, `update`, `delete`, `pause`, `resume` |
| `status_pages` | `list`, `iterate`, `get`, `create`, `update`, `delete`, `notices.create/update/delete` |
| `incidents` | `list`, `iterate`, `get` (with timeline and deploys before it) |
| `notification_channels` | `list`, `iterate`, `get`, `create`, `update`, `delete`, `test` |
| `deployments` | `list`, `iterate`, `get`, `create`, `delete` |
| `catalog` | `locations`, `check_types` |
| `me()` | the account of the token |

`list()` returns one `Page` (`data`, `meta`, `has_more`, `next_page()`); iterating a page walks
all following pages. `iterate()` is the shortcut for every item. Answers are plain dicts typed as
`TypedDict`s from `centoculus.models`.

### Errors and retries

429 and 5xx answers and network failures are retried up to `max_retries` times (default 3) with
exponential backoff, honouring `Retry-After`. After that one of these is raised, all subclasses
of `CentoculusError`:

`AuthenticationError` (401), `PlanLimitError` (402), `PermissionDeniedError` (403),
`NotFoundError` (404), `ValidationError` (422, `.errors` per field), `RateLimitError` (429,
`.retry_after`), `ServerError` (5xx), `ConnectionError` (no answer). API errors carry `status`,
`body` and `request_id`.

The client can be used as a context manager (`with Centoculus() as centoculus: …`) and accepts an
own `httpx.Client` (`http_client=`) for proxies or tests.

## New API fields

Models come from `openapi/centoculus.json`:

```sh
# in the Centoculus app
php artisan centoculus:api:export-public /tmp/openapi-public.json
# here
python scripts/generate.py /tmp/openapi-public.json
pytest
```

## License

MIT
