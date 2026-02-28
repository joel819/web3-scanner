"""
main.py — CLI entry point for the Web3 Project Discovery Tool.

Usage:
    python main.py collect     Run all collectors + scoring
    python main.py alert       Send alerts (Telegram + Email)
    python main.py dashboard   Launch Streamlit dashboard
    python main.py auto        Schedule daily collection + alerts
    python main.py all         Collect + alert + launch dashboard
"""

import sys
import os
import json
import time

# ── Add project root to path ──────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from config import DATA_DIR, PROJECTS_FILE


def banner():
    """Print a startup banner."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🚀  Web3 Project Discovery Tool                           ║
║   ─────────────────────────────────                          ║
║   Discover new & early Web3 projects from free sources       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)


def collect() -> list[dict]:
    """Run all collectors, score, and save results."""
    from collectors.hackathons import fetch_all_hackathons
    from collectors.launchpads import fetch_all_launchpads
    from collectors.funding import fetch_all_funding
    from collectors.twitter import fetch_twitter_signals
    from collectors.news_signals import fetch_crypto_news_signals
    from collectors.github_repos import search_github_repos
    from scoring import score_projects
    from utils import dedup_projects

    print("\n📡 Starting collection pipeline …\n")
    all_projects = []

    print("━" * 50)
    print("1/5  HACKATHONS")
    print("━" * 50)
    all_projects.extend(fetch_all_hackathons())

    print("\n" + "━" * 50)
    print("2/5  LAUNCHPADS & INCUBATORS")
    print("━" * 50)
    all_projects.extend(fetch_all_launchpads())

    print("\n" + "━" * 50)
    print("3/5  FUNDING ROUNDS")
    print("━" * 50)
    all_projects.extend(fetch_all_funding())

    print("\n" + "━" * 50)
    print("4/5  SOCIAL & NEWS SIGNALS (Twitter + Crypto News RSS)")
    print("━" * 50)
    all_projects.extend(fetch_twitter_signals())
    all_projects.extend(fetch_crypto_news_signals())

    print("\n" + "━" * 50)
    print("5/5  GITHUB NEW REPOS")
    print("━" * 50)
    all_projects.extend(search_github_repos())

    # Dedup + Score
    print(f"\n📊 Raw projects collected: {len(all_projects)}")
    all_projects = dedup_projects(all_projects)
    print(f"📊 After dedup: {len(all_projects)}")

    all_projects = score_projects(all_projects)
    print(f"📊 Scored and sorted: {len(all_projects)} projects")

    # Save
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(PROJECTS_FILE, "w") as f:
        json.dump(all_projects, f, indent=2, default=str)
    print(f"\n💾 Saved to {PROJECTS_FILE}")

    # Summary
    print("\n" + "═" * 50)
    print("  TOP 10 PROJECTS")
    print("═" * 50)
    for i, p in enumerate(all_projects[:10], 1):
        score = p.get("score", 0)
        name = p.get("name", "Unknown")[:40]
        source = p.get("source", "")
        badge = "🟢" if score >= 70 else "🟡" if score >= 40 else "⚪"
        print(f"  {badge} {i:2d}. [{score:5.1f}] {name:<40s} ({source})")
    print("═" * 50)

    return all_projects


def alert(projects: list[dict] = None):
    """Send Telegram and email alerts."""
    from alerts.telegram_alert import send_telegram_alert
    from alerts.email_alert import send_email_digest

    if projects is None:
        if not os.path.exists(PROJECTS_FILE):
            print("  ⚠ No data file found — run 'collect' first")
            return
        with open(PROJECTS_FILE, "r") as f:
            projects = json.load(f)

    print("\n📤 Sending alerts …\n")

    # Telegram (top 5)
    send_telegram_alert(projects, top_n=5)

    # Email (top 20)
    send_email_digest(projects, top_n=20)


def dashboard():
    """Launch the Streamlit dashboard."""
    print("\n🖥️  Launching Streamlit dashboard …\n")
    dashboard_path = os.path.join(os.path.dirname(__file__), "dashboard.py")
    os.system(f"streamlit run {dashboard_path} --server.headless true --browser.gatherUsageStats false")


def auto():
    """Schedule daily collection + alerts."""
    import schedule

    print("\n⏰ Scheduling daily collection at 08:00 UTC …\n")

    def daily_job():
        print(f"\n🕐 Running scheduled collection at {time.strftime('%Y-%m-%d %H:%M:%S UTC')} …")
        projects = collect()
        alert(projects)
        print("✅ Scheduled run complete!\n")

    # Run immediately on start
    daily_job()

    schedule.every().day.at("08:00").do(daily_job)

    print("📅 Scheduler running — press Ctrl+C to stop")
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n🛑 Scheduler stopped")


def main():
    banner()

    if len(sys.argv) < 2:
        print("Usage: python main.py <command>")
        print("")
        print("Commands:")
        print("  collect     Run all collectors + scoring")
        print("  alert       Send Telegram + email alerts")
        print("  dashboard   Launch Streamlit dashboard")
        print("  auto        Schedule daily collection + alerts")
        print("  all         Collect + alert + launch dashboard")
        print("")
        sys.exit(0)

    command = sys.argv[1].lower()

    if command == "collect":
        collect()
    elif command == "alert":
        alert()
    elif command == "dashboard":
        dashboard()
    elif command == "auto":
        auto()
    elif command == "all":
        projects = collect()
        alert(projects)
        dashboard()
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use: collect | alert | dashboard | auto | all")
        sys.exit(1)


if __name__ == "__main__":
    main()
