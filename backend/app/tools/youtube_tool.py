"""YouTube resource lookup tool with graceful search-link fallback."""

import logging
from typing import Any
from urllib.parse import quote_plus

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
PLACEHOLDER_KEYS = {"", "your-youtube-api-key", "change-me-in-production"}


def search_youtube_resources(query: str, max_results: int = 3) -> list[dict[str, Any]]:
    """Return YouTube video links via Data API v3 if configured, else curated search links."""
    clean_query = query.strip()
    if not clean_query:
        return []

    api_key = get_settings().youtube_api_key.strip()
    if api_key and api_key.lower() not in PLACEHOLDER_KEYS:
        try:
            resp = httpx.get(
                "https://www.googleapis.com/youtube/v3/search",
                params={
                    "part": "snippet",
                    "q": clean_query,
                    "type": "video",
                    "maxResults": max_results,
                    "key": api_key,
                },
                timeout=8.0,
            )
            if resp.status_code == 200:
                items = resp.json().get("items") or []
                results = []
                for item in items:
                    vid = (item.get("id") or {}).get("videoId")
                    title = (item.get("snippet") or {}).get("title")
                    if vid and title:
                        results.append(
                            {
                                "title": title,
                                "url": f"https://www.youtube.com/watch?v={vid}",
                                "source": "youtube_api",
                            }
                        )
                if results:
                    return results
        except Exception as e:
            logger.warning("YouTube API lookup failed for '%s': %s", clean_query, e)

    encoded = quote_plus(clean_query)
    return [
        {
            "title": f"YouTube: {clean_query}",
            "url": f"https://www.youtube.com/results?search_query={encoded}",
            "source": "search_link",
        }
    ]

