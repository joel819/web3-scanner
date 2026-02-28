"""
news_signals.py — Fetch early Web3 project signals from stable Crypto News RSS feeds.
Since Nitter and some aggregators have high bot protection, we use a multi-source 
RSS approach for maximum reliability.
"""

import requests
from bs4 import BeautifulSoup
from utils import safe_request, project_template, truncate
from config import REQUEST_TIMEOUT
import time

# Robust, Public RSS Feeds for Crypto News
RSS_FEEDS = [
    "https://cointelegraph.com/rss",
    "https://www.newsbtc.com/feed/",
    "https://cryptopotato.com/feed/",
    "https://bits.media/rss/",
    "https://bitcoinist.com/feed/",
]

def fetch_crypto_news_signals() -> list[dict]:
    """Fetch early Web3 signals from multiple stable RSS feeds."""
    projects = []
    print("  🔍 RSS News — fetching latest signals from multiple sources …")

    for url in RSS_FEEDS:
        print(f"    📡 Checking {url} …")
        resp = safe_request(url, timeout=REQUEST_TIMEOUT)
        if not resp:
            continue

        try:
            # Try XML parser first, fallback to lxml if needed
            soup = BeautifulSoup(resp.text, "xml")
            items = soup.find_all("item")
            
            # If xml didn't find items, try lxml (standard HTML parser)
            if not items:
                soup = BeautifulSoup(resp.text, "lxml")
                items = soup.find_all("item")

            count = 0
            for item in items[:10]: # Top 10 from each source
                title = item.find("title").get_text(strip=True) if item.find("title") else ""
                link = item.find("link").get_text(strip=True) if item.find("link") else ""
                
                # If link is inside a <link> tag usually, but sometimes it's text
                if not link and item.link:
                    link = item.link.next_sibling if item.link.next_sibling else item.link.string
                
                if not title or len(title) < 15:
                    continue
                
                # Heuristic for project names from title
                project_name = "New Signal"
                if ":" in title:
                    project_name = title.split(":")[0].strip()
                elif "[" in title and "]" in title:
                    project_name = title[title.find("[")+1 : title.find("]")]
                elif "Introduce" in title or "Launch" in title:
                    words = title.split()
                    if len(words) > 2:
                        project_name = f"{words[0]} {words[1]}"

                projects.append(project_template(
                    name=project_name,
                    description=truncate(title, 250),
                    url=link or url,
                    source=f"News ({url.split('/')[2]})",
                    category="social_signal",
                    extra={"full_title": title}
                ))
                count += 1
            print(f"      ✅ Captured {count} signals")
        except Exception as e:
            print(f"    ⚠ Error parsing {url}: {e}")

    # Deduplicate within this set by title
    seen_titles = set()
    final_projects = []
    for p in projects:
        t = p["extra"].get("full_title", "")
        if t not in seen_titles:
            seen_titles.add(t)
            final_projects.append(p)

    print(f"  ✅ Total News Signals: {len(final_projects)}")
    return final_projects
