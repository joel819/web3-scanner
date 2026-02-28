"""
funding.py — Fetch latest funding rounds from DefiLlama and RootData free APIs.
"""

from utils import safe_request, project_template, days_ago
from datetime import datetime, timezone


# ─────────────────────────────────────────────────────────────────────
# DefiLlama Raises
# ─────────────────────────────────────────────────────────────────────
def fetch_defillama_raises() -> list[dict]:
    """Fetch newest funding raises from the DefiLlama public API."""
    projects = []
    print("  🔍 DefiLlama — fetching raises …")

    resp = safe_request("https://api.llama.fi/raises")
    if not resp:
        print("  ⚠ DefiLlama API unavailable")
        return projects

    try:
        data = resp.json()
        raises = data.get("raises", data) if isinstance(data, dict) else data
        if not isinstance(raises, list):
            raises = []

        for item in raises[:50]:
            name = item.get("name", "Unknown")
            amount = item.get("amount", 0)
            round_type = item.get("round", "Unknown")
            chains = item.get("chains", [])
            category = item.get("category", "")
            investors = item.get("leadInvestors", item.get("otherInvestors", []))

            # Build description
            desc_parts = []
            if amount:
                desc_parts.append(f"${amount:,.0f}" if isinstance(amount, (int, float)) else f"${amount}")
            if round_type:
                desc_parts.append(f"{round_type} round")
            if chains:
                chain_str = ", ".join(chains) if isinstance(chains, list) else str(chains)
                desc_parts.append(f"Chains: {chain_str}")
            if category:
                desc_parts.append(f"Category: {category}")
            if investors:
                inv_str = ", ".join(investors[:3]) if isinstance(investors, list) else str(investors)
                desc_parts.append(f"Investors: {inv_str}")
            desc = " | ".join(desc_parts)

            # Timestamp from defiLlama uses unix epoch (seconds)
            ts = item.get("date", "")
            if isinstance(ts, (int, float)):
                dt = datetime.fromtimestamp(ts, tz=timezone.utc)
                ts = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            else:
                dt = None

            # Skip if older than 30 days
            if dt and days_ago(ts) > 30:
                continue

            source_url = item.get("source", "")
            defi_url = f"https://defillama.com/raises"

            projects.append(project_template(
                name=name,
                description=desc,
                url=source_url or defi_url,
                source="DefiLlama",
                category="funding",
                timestamp=str(ts),
                extra={
                    "amount": amount,
                    "round": round_type,
                    "chains": chains,
                    "investors": investors[:5] if isinstance(investors, list) else [],
                },
            ))
    except Exception as e:
        print(f"  ⚠ DefiLlama parse error: {e}")

    print(f"  ✅ DefiLlama: {len(projects)} raises")
    return projects


# ─────────────────────────────────────────────────────────────────────
# RootData
# ─────────────────────────────────────────────────────────────────────
def fetch_rootdata() -> list[dict]:
    """Fetch newest Web3 funding rounds from RootData free endpoint."""
    projects = []
    print("  🔍 RootData — fetching funding rounds …")

    # RootData public API endpoints
    endpoints = [
        "https://api.rootdata.com/open/ser_inv",
        "https://www.rootdata.com/api/ser_inv",
    ]

    for url in endpoints:
        resp = safe_request(url, params={"pageSize": 30, "pageNum": 1})
        if not resp:
            continue
        try:
            data = resp.json()
            items = data.get("data", data.get("list", data.get("result", [])))
            if isinstance(items, dict):
                items = items.get("list", items.get("items", []))
            if not isinstance(items, list):
                continue

            for item in items[:30]:
                name = item.get("project_name", item.get("name", "Unknown"))
                amount = item.get("amount", item.get("raise_amount", ""))
                round_type = item.get("round", item.get("round_name", ""))
                desc = item.get("description", item.get("intro", ""))

                desc_parts = [desc] if desc else []
                if amount:
                    desc_parts.append(f"Raised: ${amount}")
                if round_type:
                    desc_parts.append(f"Round: {round_type}")

                # RootData timestamps
                ts = item.get("newsDate", item.get("date", ""))
                # RootData typically provides epoch ms or YYYY-MM-DD
                if isinstance(ts, (int, float)):
                    if ts > 9999999999:  # ms
                        ts /= 1000
                    ts_str = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                else:
                    ts_str = str(ts) if ts else ""
                
                if ts_str and days_ago(ts_str) > 30:
                    continue

                proj_url = item.get("url", item.get("website", f"https://www.rootdata.com"))

                projects.append(project_template(
                    name=name,
                    description=" | ".join(desc_parts),
                    url=proj_url,
                    source="RootData",
                    category="funding",
                    extra={"amount": amount, "round": round_type},
                ))
            break
        except Exception as e:
            print(f"  ⚠ RootData parse error: {e}")

    # Fallback: scrape the website
    if not projects:
        from bs4 import BeautifulSoup
        resp = safe_request("https://www.rootdata.com/Fundraising")
        if resp:
            try:
                soup = BeautifulSoup(resp.text, "lxml")
                rows = soup.select("tr, [class*='fund'], [class*='raise'], [class*='invest']")
                for row in rows[:20]:
                    cells = row.select("td, span, div")
                    text = row.get_text(" | ", strip=True)
                    if len(text) > 10:
                        name = cells[0].get_text(strip=True) if cells else text[:50]
                        projects.append(project_template(
                            name=name,
                            description=text[:200],
                            url="https://www.rootdata.com/Fundraising",
                            source="RootData",
                            category="funding",
                        ))
            except Exception as e:
                print(f"  ⚠ RootData scrape error: {e}")

    print(f"  ✅ RootData: {len(projects)} raises")
    return projects


# ─────────────────────────────────────────────────────────────────────
# Combined entrypoint
# ─────────────────────────────────────────────────────────────────────
def fetch_all_funding() -> list[dict]:
    """Run all funding collectors and return combined results."""
    results = []
    for fn in [fetch_defillama_raises, fetch_rootdata]:
        try:
            results.extend(fn())
        except Exception as e:
            print(f"  ⚠ Funding collector error: {e}")
    return results
