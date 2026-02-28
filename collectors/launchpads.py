"""
launchpads.py — Scrape new projects from Colosseum, Base ecosystem, and StarkNet grants.
"""

from bs4 import BeautifulSoup
from utils import safe_request, project_template


# ─────────────────────────────────────────────────────────────────────
# Solana Colosseum
# ─────────────────────────────────────────────────────────────────────
def fetch_colosseum() -> list[dict]:
    """Scrape Colosseum for new Solana startups."""
    projects = []
    print("  🔍 Colosseum — scraping new startups …")

    urls = [
        "https://www.colosseum.org/projects",
        "https://www.colosseum.org/hackathon",
        "https://arena.colosseum.org/projects",
    ]
    for page_url in urls:
        resp = safe_request(page_url)
        if not resp:
            continue
        try:
            soup = BeautifulSoup(resp.text, "lxml")
            cards = soup.select(
                "[class*='project'], [class*='card'], "
                "a[href*='/project'], a[href*='/team']"
            )
            for card in cards[:25]:
                title_el = card.select_one("h2, h3, h4, [class*='title'], [class*='name']")
                title = title_el.get_text(strip=True) if title_el else card.get_text(strip=True)[:80]
                desc_el = card.select_one("p, [class*='desc']")
                desc = desc_el.get_text(strip=True) if desc_el else ""
                href = card.get("href", "")
                if not href:
                    link_el = card.select_one("a[href]")
                    href = link_el.get("href", "") if link_el else ""
                url = href if href.startswith("http") else f"https://www.colosseum.org{href}" if href else page_url

                github = ""
                for a in card.select("a[href*='github.com']"):
                    github = a.get("href", "")
                    break

                if title and len(title) > 3:
                    projects.append(project_template(
                        name=title, description=desc, url=url,
                        source="Colosseum", category="launchpad",
                        github_url=github,
                    ))
        except Exception as e:
            print(f"  ⚠ Colosseum scrape error: {e}")
        if projects:
            break

    print(f"  ✅ Colosseum: {len(projects)} projects")
    return projects


# ─────────────────────────────────────────────────────────────────────
# Base Ecosystem (BuildOnBase)
# ─────────────────────────────────────────────────────────────────────
def fetch_base_ecosystem() -> list[dict]:
    """Scrape Base ecosystem page for new project announcements."""
    projects = []
    print("  🔍 Base Ecosystem — scraping new announcements …")

    urls = [
        "https://www.base.org/ecosystem",
        "https://base.org/ecosystem",
    ]
    for page_url in urls:
        resp = safe_request(page_url)
        if not resp:
            continue
        try:
            soup = BeautifulSoup(resp.text, "lxml")
            cards = soup.select(
                "[class*='ecosystem'], [class*='app-card'], [class*='project'], "
                "a[href*='base.org/ecosystem/']"
            )
            for card in cards[:25]:
                title_el = card.select_one("h3, h4, span, [class*='name'], [class*='title']")
                title = title_el.get_text(strip=True) if title_el else card.get_text(strip=True)[:80]
                desc_el = card.select_one("p, [class*='desc']")
                desc = desc_el.get_text(strip=True) if desc_el else ""
                href = card.get("href", "")
                url = href if href.startswith("http") else f"https://base.org{href}" if href else page_url

                if title and len(title) > 2:
                    projects.append(project_template(
                        name=title, description=desc, url=url,
                        source="Base (BuildOnBase)", category="launchpad",
                    ))
        except Exception as e:
            print(f"  ⚠ Base ecosystem scrape error: {e}")
        if projects:
            break

    print(f"  ✅ Base Ecosystem: {len(projects)} projects")
    return projects


# ─────────────────────────────────────────────────────────────────────
# StarkNet Grants
# ─────────────────────────────────────────────────────────────────────
def fetch_starknet_grants() -> list[dict]:
    """Scrape StarkNet grants page for newly funded teams."""
    projects = []
    print("  🔍 StarkNet Grants — scraping new teams …")

    urls = [
        "https://www.starknet.io/grants/",
        "https://www.starknet.io/ecosystem/",
    ]
    for page_url in urls:
        resp = safe_request(page_url)
        if not resp:
            continue
        try:
            soup = BeautifulSoup(resp.text, "lxml")
            cards = soup.select(
                "[class*='grant'], [class*='project'], [class*='card'], "
                "a[href*='starknet.io/ecosystem/'], a[href*='starknet.io/grant']"
            )
            for card in cards[:25]:
                title_el = card.select_one("h3, h4, [class*='title'], [class*='name']")
                title = title_el.get_text(strip=True) if title_el else card.get_text(strip=True)[:80]
                desc_el = card.select_one("p, [class*='desc']")
                desc = desc_el.get_text(strip=True) if desc_el else ""
                href = card.get("href", "")
                url = href if href.startswith("http") else f"https://www.starknet.io{href}" if href else page_url

                github = ""
                for a in card.select("a[href*='github.com']"):
                    github = a.get("href", "")
                    break

                if title and len(title) > 2:
                    projects.append(project_template(
                        name=title, description=desc, url=url,
                        source="StarkNet Grants", category="launchpad",
                        github_url=github,
                    ))
        except Exception as e:
            print(f"  ⚠ StarkNet scrape error: {e}")
        if projects:
            break

    print(f"  ✅ StarkNet Grants: {len(projects)} projects")
    return projects


# ─────────────────────────────────────────────────────────────────────
# Combined entrypoint
# ─────────────────────────────────────────────────────────────────────
def fetch_all_launchpads() -> list[dict]:
    """Run all launchpad collectors and return combined results."""
    results = []
    for fn in [fetch_colosseum, fetch_base_ecosystem, fetch_starknet_grants]:
        try:
            results.extend(fn())
        except Exception as e:
            print(f"  ⚠ Launchpad collector error: {e}")
    return results
