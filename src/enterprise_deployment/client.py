"""Live client for the UK Contracts Finder OCDS search API.

No fallback data is used. Network, HTTP and schema failures are loud so a
stale or invented brief can never be presented as a live result.
"""
from __future__ import annotations
import json, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from .errors import InvalidWindowError, SchemaDriftError, SourceUnavailableError

BASE_URL = "https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search"
ALLOWED_HOST = "www.contractsfinder.service.gov.uk"
SOURCE_NAME = "UK Contracts Finder OCDS API"

def build_url(days: int = 90, now: datetime | None = None) -> str:
    if days < 1 or days > 365:
        raise InvalidWindowError("days must be between 1 and 365")
    now = now or datetime.now(timezone.utc)
    start = now - timedelta(days=days)
    query = urllib.parse.urlencode({
        "publishedFrom": start.strftime("%Y-%m-%dT%H:%M:%S"),
        "publishedTo": now.strftime("%Y-%m-%dT%H:%M:%S"),
        "stage": "planning,tender,award",
    })
    return f"{BASE_URL}?{query}"

def _check_host(url: str) -> None:
    if urllib.parse.urlparse(url).hostname != ALLOWED_HOST:
        raise SchemaDriftError(f"refusing unexpected source host in {url!r}")

def fetch_page(url: str, timeout: float = 30.0, retries: int = 3, opener=None) -> dict:
    _check_host(url)
    if timeout <= 0 or retries < 1 or retries > 5:
        raise InvalidWindowError("timeout must be positive and retries between 1 and 5")
    opener = opener or urllib.request.urlopen
    last = None
    for attempt in range(retries):
        try:
            request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "enterprise-deployment-intelligence/0.1"})
            with opener(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in (408, 429) and exc.code < 500:
                raise SourceUnavailableError(f"Contracts Finder returned HTTP {exc.code}") from exc
            if attempt + 1 < retries:
                time.sleep(0.5 * (2 ** attempt))
        except (urllib.error.URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            last = exc
            if attempt + 1 < retries:
                time.sleep(0.5 * (2 ** attempt))
    else:
        raise SourceUnavailableError(f"Contracts Finder fetch failed after {retries} attempts: {last}") from last
    if not isinstance(payload, dict) or not isinstance(payload.get("releases"), list):
        raise SchemaDriftError("OCDS payload missing releases list")
    if not all(isinstance(item, dict) for item in payload["releases"]):
        raise SchemaDriftError("OCDS releases must be objects")
    links = payload.get("links") or {}
    if not isinstance(links, dict) or (links.get("next") and not isinstance(links["next"], str)):
        raise SchemaDriftError("OCDS pagination links malformed")
    return payload

def fetch_releases(days: int = 90, max_pages: int = 10, now: datetime | None = None, opener=None) -> tuple[list[dict], dict]:
    if max_pages < 1 or max_pages > 50:
        raise InvalidWindowError("max_pages must be between 1 and 50")
    url = build_url(days=days, now=now)
    first_url = url
    releases: list[dict] = []
    pages = 0
    while url and pages < max_pages:
        payload = fetch_page(url, opener=opener)
        releases.extend(payload["releases"])
        pages += 1
        url = ((payload.get("links") or {}).get("next") or "")
        if url:
            _check_host(url)
    return releases, {"source": SOURCE_NAME, "source_url": first_url, "pages_fetched": pages,
                      "retrieved_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}
