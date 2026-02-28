"""
utils.py — Shared helper functions for the Web3 Project Discovery Tool.
"""

import time
import random
import hashlib
import requests
from datetime import datetime, timezone
from config import USER_AGENTS, REQUEST_TIMEOUT, MAX_RETRIES


def safe_request(url: str, method: str = "GET", headers: dict = None,
                 params: dict = None, timeout: int = REQUEST_TIMEOUT,
                 retries: int = MAX_RETRIES) -> requests.Response | None:
    """Make an HTTP request with retries, random user-agent, and error handling."""
    _headers = {"User-Agent": random.choice(USER_AGENTS)}
    if headers:
        _headers.update(headers)

    for attempt in range(1, retries + 1):
        try:
            resp = requests.request(
                method, url, headers=_headers, params=params,
                timeout=timeout, allow_redirects=True,
            )
            resp.raise_for_status()
            return resp
        except requests.RequestException as exc:
            print(f"  ⚠ Request failed ({attempt}/{retries}): {url} — {exc}")
            if attempt < retries:
                time.sleep(2 * attempt)
    return None


def parse_date(date_str: str) -> datetime | None:
    """Try multiple date formats and return a UTC datetime."""
    formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%b %d, %Y",
        "%d %b %Y",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, AttributeError):
            continue
    return None


def days_ago(date_str: str) -> float:
    """Return how many days ago a date string is."""
    dt = parse_date(date_str)
    if dt is None:
        return 999
    now = datetime.now(timezone.utc)
    return max(0, (now - dt).total_seconds() / 86400)


def truncate(text: str, max_len: int = 200) -> str:
    """Truncate text to max_len characters."""
    if not text:
        return ""
    text = " ".join(text.split())
    return text[:max_len] + "…" if len(text) > max_len else text


def dedup_projects(projects: list[dict]) -> list[dict]:
    """Remove duplicate projects based on URL hash."""
    seen = set()
    unique = []
    for p in projects:
        key = hashlib.md5(p.get("url", "").encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            unique.append(p)
    return unique


def project_template(
    name: str = "",
    description: str = "",
    url: str = "",
    source: str = "",
    category: str = "",
    timestamp: str = "",
    github_url: str = "",
    extra: dict = None,
) -> dict:
    """Return a standardized project dict."""
    return {
        "name": name,
        "description": truncate(description),
        "url": url,
        "source": source,
        "category": category,
        "timestamp": timestamp or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "github_url": github_url,
        "extra": extra or {},
    }
