"""Latest uploads from the company YouTube channel, with no API key.

The channel publishes an Atom feed at ``feeds/videos.xml``; it needs no key, no
quota and no admin action. Staff simply upload a video to YouTube and it shows
up on the home page at the next refresh. The feed is fetched server-side and
kept in the cache for ``YOUTUBE_FEED_CACHE_SECONDS`` so a page view never waits
on YouTube.

Every failure (offline host, changed feed, renamed channel) is swallowed: the
call returns an empty list and the template leaves the section out, so the home
page keeps working without YouTube.
"""
from __future__ import annotations

import logging
import xml.etree.ElementTree as ElementTree
from datetime import datetime
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
CACHE_KEY = "youtube:latest:{channel_id}:{limit}"
USER_AGENT = (
    "Mozilla/5.0 (compatible; technomate-site/1.0; +https://dve.growingitagency.com/)"
)
NAMESPACES = {
    "atom": "http://www.w3.org/2005/Atom",
    "media": "http://search.yahoo.com/mrss/",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}


def channel_id() -> str:
    """The configured channel id, or ``""`` when the feature is switched off."""
    return str(getattr(settings, "YOUTUBE_CHANNEL_ID", "") or "").strip()


def feed_url(channel: str | None = None) -> str:
    return FEED_URL.format(channel_id=channel or channel_id())


def _entry_text(entry: ElementTree.Element, path: str) -> str:
    found = entry.find(path, NAMESPACES)
    return (found.text or "").strip() if found is not None and found.text else ""


def _thumbnail(entry: ElementTree.Element) -> str:
    node = entry.find("media:group/media:thumbnail", NAMESPACES)
    if node is not None and node.get("url"):
        return node.get("url", "").strip()
    video_id = _entry_text(entry, "yt:videoId")
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg" if video_id else ""


def _published(entry: ElementTree.Element) -> datetime | None:
    raw = _entry_text(entry, "atom:published") or _entry_text(entry, "atom:updated")
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def parse_feed(payload: str | bytes, limit: int = 3) -> list[dict]:
    """Turn feed XML into the small dicts the template needs."""
    root = ElementTree.fromstring(payload)
    videos: list[dict] = []
    for entry in root.findall("atom:entry", NAMESPACES):
        video_id = _entry_text(entry, "yt:videoId")
        if not video_id:
            continue
        videos.append(
            {
                "id": video_id,
                "title": _entry_text(entry, "atom:title") or "YouTube video",
                "url": _entry_text(entry, "atom:link[@rel='alternate']")
                or f"https://www.youtube.com/watch?v={video_id}",
                "thumbnail": _thumbnail(entry),
                "published": _published(entry),
            }
        )
        if len(videos) >= limit:
            break
    return videos


def fetch_feed(channel: str | None = None, timeout: float | None = None) -> bytes:
    """Download the channel feed (the only network call in this module)."""
    request = Request(
        feed_url(channel),
        headers={"User-Agent": USER_AGENT, "Accept": "application/atom+xml,text/xml"},
    )
    with urlopen(  # noqa: S310 - fixed https URL built from settings
        request,
        timeout=timeout or getattr(settings, "YOUTUBE_FEED_TIMEOUT", 6),
    ) as response:
        return response.read()


def latest_videos(limit: int = 3) -> list[dict]:
    """Cached latest uploads; ``[]`` when the channel is off or unreachable."""
    channel = channel_id()
    if not channel or limit <= 0:
        return []

    key = CACHE_KEY.format(channel_id=channel, limit=limit)
    cached = cache.get(key)
    if cached is not None:
        return cached

    try:
        videos = parse_feed(fetch_feed(channel), limit=limit)
    except Exception:  # noqa: BLE001 - a failed feed must never break a page
        logger.warning("YouTube feed unavailable for channel %s", channel, exc_info=True)
        # Short negative cache: retry soon, but not on every request.
        cache.set(key, [], getattr(settings, "YOUTUBE_FEED_ERROR_CACHE_SECONDS", 300))
        return []

    cache.set(key, videos, getattr(settings, "YOUTUBE_FEED_CACHE_SECONDS", 1800))
    return videos
