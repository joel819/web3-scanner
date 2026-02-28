"""
hackathons.py — Fetch new hackathon submissions from ETHGlobal, DoraHacks, and Superteam Earn.
"""

import re
from bs4 import BeautifulSoup
from utils import safe_request, project_template, truncate


# ─────────────────────────────────────────────────────────────────────
# ETHGlobal
# ─────────────────────────────────────────────────────────────────────
def fetch_ethglobal() -> list[dict]:
    """Fetch latest ETHGlobal hackathon projects via their public API."""
    projects = []
    print("  🔍 ETHGlobal — fetching hackathon submissions …")

    # Try the showcase API first
    endpoints = [
        "https://ethglobal.com/api/showcase",
        "https://api.ethglobal.com/graphql",
    ]

    resp = safe_request(endpoints[0], params={"limit": 30})
    if resp:
        try:
            data = resp.json()
            items = data if isinstance(data, list) else data.get("data", data.get("projects", []))
            for item in items[:30]:
                name = item.get("name") or item.get("title", "Unknown")
                desc = item.get("description") or item.get("tagline", "")
                url = item.get("url") or f"https://ethglobal.com/showcase/{item.get('slug', '')}"
                github = ""
                links = item.get("links", [])
                if isinstance(links, list):
                    for link in links:
                        link_url = link if isinstance(link, str) else link.get("url", "")
                        if "github.com" in link_url:
                            github = link_url
                            break
                projects.append(project_template(
                    name=name,
                    description=desc,
                    url=url,
                    source="ETHGlobal",
                    category="hackathon",
                    github_url=github,
                    extra={"event": item.get("event", {}).get("name", "") if isinstance(item.get("event"), dict) else ""},
                ))
        except Exception as e:
            print(f"  ⚠ ETHGlobal parse error: {e}")

    # Fallback: scrape the showcase page
    if not projects:
        resp = safe_request("https://ethglobal.com/showcase")
        if resp:
            try:
                soup = BeautifulSoup(resp.text, "lxml")
                cards = soup.select("a[href*='/showcase/']")[:30]
                for card in cards:
                    href = card.get("href", "")
                    if "/showcase/" not in href:
                        continue
                    name = card.get_text(strip=True)[:100] or href.split("/")[-1]
                    projects.append(project_template(
                        name=name,
                        url=f"https://ethglobal.com{href}" if href.startswith("/") else href,
                        source="ETHGlobal",
                        category="hackathon",
                    ))
            except Exception as e:
                print(f"  ⚠ ETHGlobal scrape error: {e}")

    print(f"  ✅ ETHGlobal: {len(projects)} projects")
    return projects


# ─────────────────────────────────────────────────────────────────────
# DoraHacks
# ─────────────────────────────────────────────────────────────────────
def fetch_dorahacks() -> list[dict]:
    """Scrape newest DoraHacks bounty / hackathon submissions."""
    projects = []
    print("  🔍 DoraHacks — scraping bounties …")

    urls = [
        "https://dorahacks.io/bounty",
        "https://dorahacks.io/hackathon",
    ]
    for page_url in urls:
        resp = safe_request(page_url)
        if not resp:
            continue
        try:
            soup = BeautifulSoup(resp.text, "lxml")
            # Try card-based selectors
            cards = soup.select(".bounty-card, .hack-card, [class*='project'], [class*='bounty']")
            if not cards:
                cards = soup.select("a[href*='/buidl/'], a[href*='/bounty/']")

            for card in cards[:20]:
                title_el = card.select_one("h3, h4, .title, [class*='title']")
                title = title_el.get_text(strip=True) if title_el else card.get_text(strip=True)[:80]
                desc_el = card.select_one("p, .desc, [class*='desc']")
                desc = desc_el.get_text(strip=True) if desc_el else ""

                href = card.get("href", "")
                if not href:
                    link_el = card.select_one("a[href]")
                    href = link_el.get("href", "") if link_el else ""
                url = f"https://dorahacks.io{href}" if href.startswith("/") else href

                # Look for GitHub links
                github = ""
                for a in card.select("a[href*='github.com']"):
                    github = a.get("href", "")
                    break

                if title and len(title) > 3:
                    projects.append(project_template(
                        name=title,
                        description=desc,
                        url=url,
                        source="DoraHacks",
                        category="hackathon",
                        github_url=github,
                    ))
        except Exception as e:
            print(f"  ⚠ DoraHacks scrape error: {e}")

    print(f"  ✅ DoraHacks: {len(projects)} projects")
    return projects


# ─────────────────────────────────────────────────────────────────────
# Superteam Earn
# ─────────────────────────────────────────────────────────────────────
def fetch_superteam_earn() -> list[dict]:
    """Scrape Superteam Earn for new opportunities."""
    projects = []
    print("  🔍 Superteam Earn — scraping opportunities …")

    # Try API first
    api_url = "https://earn.superteam.fun/api/listings"
    resp = safe_request(api_url, params={"take": 30, "type": "bounty"})
    if resp:
        try:
            data = resp.json()
            items = data if isinstance(data, list) else data.get("listings", data.get("data", []))
            for item in items[:30]:
                title = item.get("title", "Unknown")
                desc = item.get("description", "") or item.get("shortDescription", "")
                slug = item.get("slug", "")
                url = item.get("url", f"https://earn.superteam.fun/listings/{slug}")
                projects.append(project_template(
                    name=title,
                    description=desc,
                    url=url,
                    source="Superteam Earn",
                    category="hackathon",
                    extra={"reward": item.get("rewardAmount", ""), "token": item.get("token", "")},
                ))
        except Exception as e:
            print(f"  ⚠ Superteam API error: {e}")

    # Fallback: scrape
    if not projects:
        resp = safe_request("https://earn.superteam.fun/opportunities/")
        if resp:
            try:
                soup = BeautifulSoup(resp.text, "lxml")
                cards = soup.select("a[href*='/listings/'], [class*='listing'], [class*='opportunity']")
                for card in cards[:20]:
                    title_el = card.select_one("h3, h4, p, [class*='title']")
                    title = title_el.get_text(strip=True) if title_el else card.get_text(strip=True)[:80]
                    href = card.get("href", "")
                    url = f"https://earn.superteam.fun{href}" if href.startswith("/") else href or "https://earn.superteam.fun"
                    if title and len(title) > 3:
                        projects.append(project_template(
                            name=title,
                            url=url,
                            source="Superteam Earn",
                            category="hackathon",
                        ))
            except Exception as e:
                print(f"  ⚠ Superteam scrape error: {e}")

    print(f"  ✅ Superteam Earn: {len(projects)} projects")
    return projects


# ─────────────────────────────────────────────────────────────────────
# Combined entrypoint
# ─────────────────────────────────────────────────────────────────────
def fetch_all_hackathons() -> list[dict]:
    """Run all hackathon collectors and return combined results."""
    results = []
    for fn in [fetch_ethglobal, fetch_dorahacks, fetch_superteam_earn]:
        try:
            results.extend(fn())
        except Exception as e:
            print(f"  ⚠ Hackathon collector error: {e}")
    return results
