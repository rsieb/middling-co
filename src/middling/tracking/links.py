"""Trackable link generator for attribution tracking.

Generates UTM-tagged links for Reddit comments and other sources.

Usage:
    from middling.tracking import create_trackable_link, log_link

    link = create_trackable_link(
        subreddit="AskPolitics",
        thread_id="abc123",
    )

    log_link(link, "r/AskPolitics - How to fact-check claims?")
"""

import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

# Default base URL (can be overridden)
DEFAULT_BASE_URL = "https://bullspin.app"

# Log file location (relative to working directory)
LINKS_LOG_FILE = Path("tracking_links_log.json")


def create_trackable_link(
    subreddit: str,
    thread_id: str,
    date: str | None = None,
    base_url: str = DEFAULT_BASE_URL,
) -> str:
    """Create a trackable link with UTM parameters.

    Args:
        subreddit: Name of subreddit (e.g., "AskPolitics")
        thread_id: Reddit thread ID or slug
        date: Date string (YYYY-MM-DD), defaults to today
        base_url: Base URL for the app

    Returns:
        Full trackable URL with UTM parameters

    Example:
        >>> create_trackable_link("AskPolitics", "abc123")
        'https://bullspin.app?utm_source=reddit&utm_medium=comment&utm_campaign=askpolitics-abc123&utm_content=2025-11-28'
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    # Clean subreddit name (remove r/ if present, lowercase)
    subreddit_clean = subreddit.lower().replace("r/", "")

    # Build UTM parameters
    utm_params = {
        "utm_source": "reddit",
        "utm_medium": "comment",
        "utm_campaign": f"{subreddit_clean}-{thread_id}",
        "utm_content": date,
    }

    return f"{base_url}?{urlencode(utm_params)}"


def _load_log() -> dict:
    """Load the links log file."""
    try:
        with open(LINKS_LOG_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {"links": []}


def _save_log(log: dict) -> None:
    """Save the links log file."""
    with open(LINKS_LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)


def log_link(
    link: str,
    thread_description: str,
    subreddit: str | None = None,
    thread_url: str | None = None,
) -> dict:
    """Log a trackable link to JSON file for later analysis.

    Args:
        link: The trackable URL that was created
        thread_description: Brief description of the thread
        subreddit: Subreddit name (optional)
        thread_url: Full Reddit thread URL (optional)

    Returns:
        Link entry dict
    """
    log = _load_log()

    entry = {
        "link": link,
        "created_at": datetime.now().isoformat(),
        "thread_description": thread_description,
        "subreddit": subreddit,
        "thread_url": thread_url,
        "status": "pending",  # pending, posted, clicked, signup
        "clicks": 0,
        "signups": 0,
    }

    log["links"].append(entry)
    _save_log(log)

    return entry


def update_link_status(
    link: str,
    status: str | None = None,
    clicks: int | None = None,
    signups: int | None = None,
) -> dict | None:
    """Update status of a tracked link.

    Args:
        link: The trackable URL to update
        status: New status (optional)
        clicks: Click count (optional)
        signups: Signup count (optional)

    Returns:
        Updated entry dict or None if not found
    """
    log = _load_log()

    for entry in log["links"]:
        if entry["link"] == link:
            if status is not None:
                entry["status"] = status
            if clicks is not None:
                entry["clicks"] = clicks
            if signups is not None:
                entry["signups"] = signups
            entry["updated_at"] = datetime.now().isoformat()

            _save_log(log)
            return entry

    return None


def get_summary() -> dict:
    """Get summary statistics of all tracked links.

    Returns:
        Summary dict with totals and per-subreddit breakdown
    """
    log = _load_log()

    if not log["links"]:
        return {
            "total_links": 0,
            "total_clicks": 0,
            "total_signups": 0,
            "conversion_rate": 0,
            "by_subreddit": {},
        }

    total_links = len(log["links"])
    total_clicks = sum(entry.get("clicks", 0) for entry in log["links"])
    total_signups = sum(entry.get("signups", 0) for entry in log["links"])

    # Aggregate by subreddit
    by_subreddit: dict[str, dict] = {}
    for entry in log["links"]:
        subreddit = entry.get("subreddit") or "unknown"
        if subreddit not in by_subreddit:
            by_subreddit[subreddit] = {"links": 0, "clicks": 0, "signups": 0}
        by_subreddit[subreddit]["links"] += 1
        by_subreddit[subreddit]["clicks"] += entry.get("clicks", 0)
        by_subreddit[subreddit]["signups"] += entry.get("signups", 0)

    return {
        "total_links": total_links,
        "total_clicks": total_clicks,
        "total_signups": total_signups,
        "conversion_rate": (total_signups / total_clicks * 100) if total_clicks > 0 else 0,
        "by_subreddit": by_subreddit,
    }


def print_summary() -> None:
    """Print formatted summary of all tracked links."""
    summary = get_summary()

    print("=" * 60)
    print("TRACKING SUMMARY")
    print("=" * 60)
    print(f"\nTotal links created: {summary['total_links']}")
    print(f"Total clicks: {summary['total_clicks']}")
    print(f"Total signups: {summary['total_signups']}")
    print(f"Conversion rate: {summary['conversion_rate']:.2f}%")

    if summary["by_subreddit"]:
        print("\nBy Subreddit:")
        print("-" * 60)
        for subreddit, stats in summary["by_subreddit"].items():
            print(f"\n{subreddit}:")
            print(f"  Links: {stats['links']}")
            print(f"  Clicks: {stats['clicks']}")
            print(f"  Signups: {stats['signups']}")
            if stats["clicks"] > 0:
                conv = stats["signups"] / stats["clicks"] * 100
                print(f"  Conversion: {conv:.2f}%")

    print("\n" + "=" * 60)
