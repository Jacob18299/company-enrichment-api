"""
sources.py - the part that CALLS an external API.

This is the "consuming an API" half of the project. We use Wikipedia's free
public REST API, which needs no account and no key, to fetch real factual
information about whatever the user asked for.

The flow: given a search term, ask Wikipedia for its page summary. If a page
exists, return the raw text and a link. If not, return None so the rest of the
app can respond gracefully instead of crashing.
"""

from __future__ import annotations

import requests

# Wikipedia's REST API. {title} gets swapped for the search term.
# No API key required - it's free and public.
WIKIPEDIA_SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"


def fetch_summary(query: str) -> dict | None:
    """Look up a term on Wikipedia and return its summary, or None if missing.

    Returns a dict like:
        {"title": "...", "extract": "...", "url": "..."}
    or None if there's no usable page.
    """
    # Wikipedia expects spaces as underscores in the URL path.
    title = query.strip().replace(" ", "_")
    url = WIKIPEDIA_SUMMARY_URL.format(title=title)

    try:
        # A short timeout so a slow network can't hang the whole request.
        response = requests.get(
            url, timeout=10, headers={"User-Agent": "enrichment-api/1.0"}
        )
    except requests.RequestException:
        # Network problem (offline, DNS, timeout) - treat as "not found".
        return None

    # 404 means Wikipedia has no page for this term.
    if response.status_code != 200:
        return None

    data = response.json()

    # Disambiguation pages ("did you mean...") aren't useful as a fact source.
    if data.get("type") == "disambiguation":
        return None

    extract = (data.get("extract") or "").strip()
    if not extract:
        return None

    return {
        "title": data.get("title", query),
        "extract": extract,
        "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
    }
