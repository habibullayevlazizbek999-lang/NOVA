"""Read-only access to NASA's public science RSS feed.

Every headline, summary and timestamp returned here comes from the parsed feed.
Nothing is invented or rewritten. A short TTL cache plus HTTP validators keep
the page responsive and let a NASA outage degrade to a clearly labelled cached
copy instead of a broken panel.
"""
from __future__ import annotations

import html
import re
from datetime import datetime, timezone as dt_timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone as dj_timezone

SOURCE_NAME = "NASA Science"
SOURCE_URL = "https://science.nasa.gov/"
MAX_FEED_BYTES = 2_000_000
SUMMARY_LIMIT = 240
NAMESPACE_FIX_RE = re.compile(r'(?<=")(?=xmlns:)')
TAG_RE = re.compile(r"<[^>]*>")
WHITESPACE_RE = re.compile(r"\s+")


def _now_iso():
    return (
        dj_timezone.now()
        .astimezone(dt_timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )


def _parse_date(value):
    """Normalise an HTTP or ISO date to UTC without guessing missing dates."""
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt_timezone.utc)
    return parsed.astimezone(dt_timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_cached_time(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt_timezone.utc)
    return parsed.astimezone(dt_timezone.utc)


def _plain_text(value):
    if not value:
        return ""
    return WHITESPACE_RE.sub(" ", html.unescape(TAG_RE.sub(" ", value))).strip()


def _shorten(value):
    if len(value) <= SUMMARY_LIMIT:
        return value
    shortened = value[:SUMMARY_LIMIT].rsplit(" ", 1)[0].rstrip(",;:")
    return shortened + "…"


def _is_nasa_https_url(value):
    """Accept only HTTPS URLs on nasa.gov or one of its subdomains."""
    if not value:
        return False
    try:
        parts = urlsplit(value.strip())
        host = (parts.hostname or "").lower()
        port = parts.port
    except (TypeError, ValueError):
        return False
    return (
        parts.scheme == "https"
        and bool(host)
        and (host == "nasa.gov" or host.endswith(".nasa.gov"))
        and port in (None, 443)
        and not parts.username
        and not parts.password
    )


def _fallback(feed_url):
    """Honest empty state: no feed data was available, so no dates are claimed."""
    return {
        "status": "fallback",
        "source": {"name": SOURCE_NAME, "url": SOURCE_URL, "feed_url": feed_url},
        "published_at": None,
        "source_updated_at": None,
        "fetched_at": None,
        "checked_at": _now_iso(),
        "stale": False,
        "items": [],
    }


def _cached_payload(record, stale=False):
    payload = dict(record["payload"])
    payload["status"] = "cached"
    payload["stale"] = stale
    payload["checked_at"] = _now_iso()
    return payload


def _parse_feed(raw, feed_url):
    # NASA's science feed currently ships malformed adjacent xmlns attributes;
    # inserting the missing separator makes it valid XML without changing data.
    text = NAMESPACE_FIX_RE.sub(" ", raw.decode("utf-8", "replace"))
    root = ET.fromstring(text)
    channel = root.find("channel")
    if channel is None:
        raise ValueError("Feed has no channel")

    channel_link = _plain_text(channel.findtext("link"))
    source_url = channel_link if _is_nasa_https_url(channel_link) else SOURCE_URL
    source_name = _plain_text(channel.findtext("title")) or SOURCE_NAME
    source_updated_at = _parse_date(channel.findtext("lastBuildDate"))

    items = []
    limit = max(1, settings.SCIENCE_FEED_MAX_ITEMS)
    for node in channel.findall("item"):
        title = _plain_text(node.findtext("title"))
        link = _plain_text(node.findtext("link"))
        if not title or not _is_nasa_https_url(link):
            continue
        items.append(
            {
                "id": (_plain_text(node.findtext("guid")) or link)[:300],
                "title": title[:240],
                "url": link,
                "published_at": _parse_date(node.findtext("pubDate")),
                "summary": _shorten(_plain_text(node.findtext("description"))),
            }
        )
        if len(items) >= limit:
            break

    published_at = max(
        (item["published_at"] for item in items if item["published_at"]),
        default=None,
    )
    fetched_at = _now_iso()
    return {
        "status": "live",
        "source": {"name": source_name, "url": source_url, "feed_url": feed_url},
        "published_at": published_at,
        "source_updated_at": source_updated_at,
        "fetched_at": fetched_at,
        "checked_at": fetched_at,
        "stale": False,
        "items": items,
    }


def _request_feed(feed_url, record):
    headers = {
        "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        "User-Agent": "NOVA-Education/1.0 (public science feed reader)",
    }
    if record:
        etag = record.get("etag")
        last_modified = record.get("last_modified")
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified
    with urlopen(Request(feed_url, headers=headers), timeout=settings.SCIENCE_FEED_TIMEOUT) as response:
        raw = response.read(MAX_FEED_BYTES + 1)
        if len(raw) > MAX_FEED_BYTES:
            raise ValueError("Feed response is too large")
        return raw, response.headers.get("ETag"), response.headers.get("Last-Modified")


def get_science_feed():
    """Return a live, cached or fallback science-feed payload."""
    feed_url = settings.SCIENCE_FEED_URL
    cache_key = settings.SCIENCE_FEED_CACHE_KEY
    ttl = max(60, settings.SCIENCE_FEED_CACHE_TTL)

    if not settings.SCIENCE_FEED_ENABLED:
        return _fallback(feed_url)

    record = cache.get(cache_key)
    if not isinstance(record, dict) or "payload" not in record:
        record = None
    if record:
        cached_at = _parse_cached_time(record.get("cached_at"))
        if cached_at and (dj_timezone.now() - cached_at).total_seconds() < ttl:
            return _cached_payload(record)

    try:
        raw, etag, last_modified = _request_feed(feed_url, record)
    except HTTPError as error:
        if error.code == 304 and record:
            refreshed = dict(record)
            refreshed["cached_at"] = _now_iso()
            refreshed["etag"] = (error.headers.get("ETag") if error.headers else None) or record.get("etag")
            refreshed["last_modified"] = (
                error.headers.get("Last-Modified") if error.headers else None
            ) or record.get("last_modified")
            cache.set(cache_key, refreshed, ttl)
            return _cached_payload(refreshed)
        return _cached_payload(record, stale=True) if record else _fallback(feed_url)
    except (URLError, OSError, ValueError) as error:
        return _cached_payload(record, stale=True) if record else _fallback(feed_url)

    try:
        payload = _parse_feed(raw, feed_url)
    except (ET.ParseError, ValueError, UnicodeError):
        return _cached_payload(record, stale=True) if record else _fallback(feed_url)

    refreshed = {
        "payload": payload,
        "etag": etag,
        "last_modified": last_modified,
        "cached_at": _now_iso(),
    }
    cache.set(cache_key, refreshed, ttl)
    return dict(payload)
