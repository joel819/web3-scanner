"""
github_repos.py — Discover new Web3 repositories on GitHub using the Search API.
"""

import time
from datetime import datetime, timedelta, timezone
from config import GITHUB_KEYWORDS, GITHUB_TOKEN
from utils import safe_request, project_template


def search_github_repos(days_back: int = 5, max_per_keyword: int = 15) -> list[dict]:
    """
    Search GitHub for repos created in the last `days_back` days
    matching Web3 keywords.
    """
    projects = []
    print(f"  🔍 GitHub — searching repos created in last {days_back} days …")

    since = (datetime.now(timezone.utc) - timedelta(days=days_back)).strftime("%Y-%m-%d")
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    seen_urls = set()

    for keyword in GITHUB_KEYWORDS:
        query = f"{keyword} created:>{since}"
        params = {
            "q": query,
            "sort": "updated",
            "order": "desc",
            "per_page": max_per_keyword,
        }

        resp = safe_request(
            "https://api.github.com/search/repositories",
            headers=headers,
            params=params,
            retries=2,
        )
        if not resp:
            continue

        try:
            data = resp.json()
            items = data.get("items", [])
            for repo in items:
                repo_url = repo.get("html_url", "")
                if repo_url in seen_urls:
                    continue
                seen_urls.add(repo_url)

                name = repo.get("full_name", repo.get("name", "Unknown"))
                desc = repo.get("description", "") or ""
                stars = repo.get("stargazers_count", 0)
                language = repo.get("language", "")
                created = repo.get("created_at", "")
                updated = repo.get("updated_at", "")
                topics = repo.get("topics", [])
                forks = repo.get("forks_count", 0)

                projects.append(project_template(
                    name=name,
                    description=desc,
                    url=repo_url,
                    source="GitHub",
                    category="github",
                    timestamp=created,
                    github_url=repo_url,
                    extra={
                        "stars": stars,
                        "language": language,
                        "forks": forks,
                        "topics": topics,
                        "updated_at": updated,
                        "keyword": keyword,
                    },
                ))
        except Exception as e:
            print(f"  ⚠ GitHub search error for '{keyword}': {e}")

        # Rate-limit: unauthenticated = 10 req/min, authenticated = 30 req/min
        # We use a shorter sleep here to avoid timing out the full collection
        time.sleep(2 if not GITHUB_TOKEN else 1)

    print(f"  ✅ GitHub: {len(projects)} repos discovered")
    return projects
