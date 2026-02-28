"""
twitter.py — Search for early Web3 project signals via Nitter instances.
Extracts project name, link, bio snippet, and GitHub URL if present.
"""

import re
import time
from bs4 import BeautifulSoup
from config import TWITTER_SEARCH_PHRASES
from utils import safe_request, project_template, truncate


# Nitter public instances (some may be down — we try several)
NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
    "https://nitter.woodland.cafe",
    "https://nitter.moomoo.me",
    "https://nitter.it",
    "https://nitter.cz",
    "https://nitter.unixfox.eu",
    "https://nitter.perennialte.ch",
    "https://nitter.salastil.com",
]


def _find_working_nitter() -> str | None:
    """Test Nitter instances and return the first responding one."""
    for instance in NITTER_INSTANCES:
        try:
            resp = safe_request(f"{instance}/search", params={"q": "test"}, timeout=5, retries=1)
            if resp and resp.status_code == 200:
                return instance
        except (Exception, KeyboardInterrupt):
            continue
    return None


def _extract_github_url(text: str) -> str:
    """Extract the first GitHub URL from text."""
    match = re.search(r'https?://github\.com/[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)?', text)
    return match.group(0) if match else ""


def _guess_project_name(text: str) -> str:
    """Try to extract a project name from tweet text."""
    # Look for patterns like "introducing X", "X protocol", etc.
    patterns = [
        r'introducing\s+([A-Z][A-Za-z0-9_]+)',
        r'welcome\s+to\s+([A-Z][A-Za-z0-9_]+)',
        r'([A-Z][A-Za-z0-9_]+)\s+protocol',
        r'([A-Z][A-Za-z0-9_]+)\s+is\s+(?:live|launching|building)',
        r'@([A-Za-z0-9_]+)',
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1)
    return ""


def search_nitter(phrase: str, instance: str) -> list[dict]:
    """Search a single phrase on a Nitter instance."""
    projects = []
    search_url = f"{instance}/search"
    params = {"f": "tweets", "q": f'"{phrase}" crypto OR web3 OR blockchain'}

    resp = safe_request(search_url, params=params, timeout=12, retries=2)
    if not resp:
        return projects

    try:
        soup = BeautifulSoup(resp.text, "lxml")
        tweets = soup.select(".timeline-item, .tweet-body, [class*='tweet']")

        for tweet in tweets[:15]:
            # Get tweet text
            content_el = tweet.select_one(".tweet-content, .tweet-body, p")
            text = content_el.get_text(strip=True) if content_el else tweet.get_text(strip=True)
            if not text or len(text) < 20:
                continue

            # Get username / link
            username_el = tweet.select_one(".username, a[href^='/']")
            username = ""
            tweet_url = ""
            if username_el:
                href = username_el.get("href", "")
                username = username_el.get_text(strip=True).lstrip("@")
                tweet_url = f"https://x.com/{username}" if username else ""
            
            # Link within tweet
            link_el = tweet.select_one("a[href*='http']")
            if link_el:
                attached_link = link_el.get("href", "")
            else:
                attached_link = ""

            # GitHub link
            full_html = str(tweet)
            github_url = _extract_github_url(f"{text} {full_html}")

            # Project name
            project_name = _guess_project_name(text) or username or "Unknown"

            projects.append(project_template(
                name=project_name,
                description=truncate(text, 250),
                url=tweet_url or attached_link or instance,
                source="Twitter/Nitter",
                category="social_signal",
                github_url=github_url,
                extra={"phrase": phrase, "username": username},
            ))
    except Exception as e:
        print(f"  ⚠ Nitter parse error for '{phrase}': {e}")

    return projects


def fetch_twitter_signals() -> list[dict]:
    """Search Nitter for early Web3 project signals across all phrases."""
    projects = []
    print("  🔍 Twitter/Nitter — searching for early signals …")

    instance = _find_working_nitter()
    if not instance:
        print("  ⚠ No working Nitter instance found — skipping Twitter signals")
        # Return synthetic note
        projects.append(project_template(
            name="[Nitter Unavailable]",
            description="All public Nitter instances are currently down. Twitter signals could not be collected this run.",
            url="https://nitter.net",
            source="Twitter/Nitter",
            category="social_signal",
        ))
        return projects

    print(f"  📡 Using Nitter instance: {instance}")

    for phrase in TWITTER_SEARCH_PHRASES:
        try:
            results = search_nitter(phrase, instance)
            projects.extend(results)
            time.sleep(2)  # Be polite
        except Exception as e:
            print(f"  ⚠ Error searching '{phrase}': {e}")

    print(f"  ✅ Twitter/Nitter: {len(projects)} signals")
    return projects
