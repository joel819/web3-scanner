"""
dashboard.py — Streamlit dashboard for the Web3 Project Discovery Tool.
Run: streamlit run dashboard.py
"""

import json
import os
import sys
import pandas as pd
import streamlit as st
from datetime import datetime, timezone
import html
import re

# ── Add project root to path ──────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from config import PROJECTS_FILE, DATA_DIR


# ── Page Config ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Web3 Discovery Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    :root {
        --bg-main: #09090b;
        --bg-card: #18181b;
        --bg-sidebar: #101014;
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --accent-primary: #6366f1;
        --accent-secondary: #a855f7;
        --border-color: rgba(255, 255, 255, 0.1);
    }

    * { font-family: 'Inter', sans-serif; }

    .stApp { background-color: var(--bg-main); color: var(--text-primary); }
    [data-testid="stSidebar"] { background-color: var(--bg-sidebar); border-right: 1px solid var(--border-color); }

    .header-title {
        background: linear-gradient(135deg, #818cf8 0%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin-bottom: 0.5rem;
    }

    .header-subtitle { color: var(--text-secondary); font-size: 1.1rem; margin-bottom: 2rem; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 20px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        border-color: var(--accent-primary);
    }
    div[data-testid="stMetricValue"] {
        font-size: 2.25rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    div[data-testid="stMetricLabel"] { color: var(--text-secondary) !important; font-weight: 500; }

    /* Project Cards */
    .project-card {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 16px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .project-card:hover {
        border-color: rgba(99, 102, 241, 0.4);
        background: rgba(255, 255, 255, 0.02);
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
    }

    .project-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; }
    .project-name { font-size: 1.25rem; font-weight: 700; color: #fff; text-decoration: none; }
    .project-score-badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
    }
    .score-high { background: rgba(34, 197, 94, 0.1); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.2); }
    .score-mid { background: rgba(234, 179, 8, 0.1); color: #facc15; border: 1px solid rgba(234, 179, 8, 0.2); }
    .score-low { background: rgba(148, 163, 184, 0.1); color: #94a3b8; border: 1px solid rgba(148, 163, 184, 0.2); }

    .project-desc { color: var(--text-secondary); line-height: 1.6; margin-bottom: 16px; font-size: 0.95rem; }

    .project-footer { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }
    .tag {
        background: rgba(255,255,255,0.05);
        color: var(--text-secondary);
        padding: 2px 10px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        border: 1px solid var(--border-color);
    }
    .tag-source { color: var(--accent-primary); border-color: rgba(99, 102, 241, 0.2); }

    /* Tabs Customization */
    .stTabs [data-baseweb="tab-list"] { background: transparent; border-bottom: 1px solid var(--border-color); gap: 24px; }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: var(--text-secondary);
        font-weight: 600;
        padding: 12px 4px;
        border: none;
        border-bottom: 2px solid transparent;
        transition: all 0.2s;
    }
    .stTabs [aria-selected="true"] {
        color: var(--accent-primary) !important;
        border-bottom: 2px solid var(--accent-primary) !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: var(--bg-main); }
    ::-webkit-scrollbar-thumb { background: #27272a; border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: #3f3f46; }

    /* Search bar */
    div[data-testid="stTextInput"] input {
        background-color: rgba(255,255,255,0.03) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        color: #fff !important;
    }
    div[data-testid="stTextInput"] input:focus { border-color: var(--accent-primary) !important; }
</style>
""", unsafe_allow_html=True)


# ── Data Loading ──────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_projects() -> list[dict]:
    """Load projects from the JSON data file."""
    if not os.path.exists(PROJECTS_FILE):
        return []
    try:
        with open(PROJECTS_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def projects_to_df(projects: list[dict]) -> pd.DataFrame:
    """Convert project list to a display-ready DataFrame."""
    if not projects:
        return pd.DataFrame()

    rows = []
    for p in projects:
        extra = p.get("extra", {})
        rows.append({
            "Score": p.get("score", 0),
            "Name": p.get("name", ""),
            "Source": p.get("source", ""),
            "Category": p.get("category", ""),
            "Description": p.get("description", ""),
            "URL": p.get("url", ""),
            "GitHub": p.get("github_url", ""),
            "Stars": extra.get("stars", ""),
            "Language": extra.get("language", ""),
            "Timestamp": p.get("timestamp", ""),
        })

    df = pd.DataFrame(rows)
    df = df.sort_values("Score", ascending=False).reset_index(drop=True)
    return df


def strip_html_tags(text: str) -> str:
    """Remove HTML tags from a string using regex."""
    if not text:
        return ""
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text)


# ── Run Collection from Dashboard ────────────────────────────────────
def run_collection():
    """Run the collection pipeline from within the dashboard."""
    try:
        from collectors.hackathons import fetch_all_hackathons
        from collectors.launchpads import fetch_all_launchpads
        from collectors.funding import fetch_all_funding
        from collectors.twitter import fetch_twitter_signals
        from collectors.github_repos import search_github_repos
        from scoring import score_projects
        from utils import dedup_projects

        all_projects = []

        with st.spinner("🔍 Fetching hackathon submissions …"):
            all_projects.extend(fetch_all_hackathons())

        with st.spinner("🏗️ Scraping launchpads …"):
            all_projects.extend(fetch_all_launchpads())

        with st.spinner("💰 Fetching funding rounds …"):
            all_projects.extend(fetch_all_funding())

        with st.spinner("🐦 Searching Twitter/Nitter …"):
            all_projects.extend(fetch_twitter_signals())

        with st.spinner("💻 Discovering GitHub repos …"):
            all_projects.extend(search_github_repos())

        all_projects = dedup_projects(all_projects)
        all_projects = score_projects(all_projects)

        os.makedirs(DATA_DIR, exist_ok=True)
        with open(PROJECTS_FILE, "w") as f:
            json.dump(all_projects, f, indent=2, default=str)

        st.cache_data.clear()
        return all_projects
    except Exception as e:
        st.error(f"Collection failed: {e}")
        return []


# ── Main Dashboard ────────────────────────────────────────────────────
def main():
    # Header
    st.markdown('<h1 class="header-title">🚀 Web3 Project Discovery</h1>', unsafe_allow_html=True)
    st.markdown('<p class="header-subtitle">Discover new and emerging Web3 projects from hackathons, funding rounds, GitHub, and social signals</p>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Controls")
        if st.button("🔄 Run Collection Now", use_container_width=True, type="primary"):
            projects = run_collection()
            if projects:
                st.success(f"✅ Collected {len(projects)} projects!")
            else:
                st.warning("No projects collected — check logs")

        st.markdown("---")
        st.markdown("## 🔍 Filters")

        # Load data
        projects = load_projects()

        if not projects:
            st.warning("No data yet. Click **Run Collection Now** to start.")
            st.stop()

        # Filters
        all_sources = sorted(set(p.get("source", "") for p in projects))
        all_categories = sorted(set(p.get("category", "") for p in projects))

        selected_sources = st.multiselect("Sources", all_sources, default=all_sources)
        selected_categories = st.multiselect("Categories", all_categories, default=all_categories)
        min_score = st.slider("Minimum Score", 0, 100, 0)

        st.markdown("---")
        view_mode = st.radio("Display Mode", ["Cards (Premium)", "Table (Classic)"], index=0)
        
        st.markdown("---")
        search_query = st.text_input("🔎 Search projects", placeholder="e.g. defi, solana, protocol …")

    # Apply filters
    filtered = [
        p for p in projects
        if p.get("source", "") in selected_sources
        and p.get("category", "") in selected_categories
        and p.get("score", 0) >= min_score
    ]

    if search_query:
        q = search_query.lower()
        filtered = [
            p for p in filtered
            if q in p.get("name", "").lower()
            or q in p.get("description", "").lower()
            or q in p.get("source", "").lower()
            or q in json.dumps(p.get("extra", {})).lower()
        ]

    # Metric cards
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Projects", len(filtered))
    with col2:
        promising = len([p for p in filtered if p.get("score", 0) >= 70])
        st.metric("Most Promising", promising)
    with col3:
        github_count = len([p for p in filtered if p.get("category") == "github"])
        st.metric("GitHub Repos", github_count)
    with col4:
        funding_count = len([p for p in filtered if p.get("category") == "funding"])
        st.metric("Funding Rounds", funding_count)
    with col5:
        hackathon_count = len([p for p in filtered if p.get("category") == "hackathon"])
        st.metric("Hackathons", hackathon_count)

    st.markdown("---")

    # Tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📋 New Projects Today",
        "⭐ Most Promising",
        "💻 GitHub Emerging",
        "🏆 Hackathon Subs",
        "💰 Funding Rounds",
        "🐦 X/Nitter Signals",
    ])

    def display_tab(project_list: list[dict], empty_msg: str = "No projects found"):
        if not project_list:
            st.info(empty_msg)
            return

        if view_mode == "Table (Classic)":
            df = projects_to_df(project_list)
            st.dataframe(
                df,
                use_container_width=True,
                height=600,
                column_config={
                    "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
                    "URL": st.column_config.LinkColumn("URL", display_text="🔗 Open"),
                    "GitHub": st.column_config.LinkColumn("GitHub", display_text="💻 Repo"),
                    "Stars": st.column_config.NumberColumn("⭐", format="%d"),
                },
            )
            return

        cols = st.columns(2)
        for i, p in enumerate(project_list):
            with cols[i % 2]:
                score = p.get("score", 0)
                badge_class = "score-high" if score >= 70 else "score-mid" if score >= 40 else "score-low"
                
                # Escape dynamic content and strip any residual HTML
                name = html.escape(strip_html_tags(p.get("name", "Unknown")))
                desc = html.escape(strip_html_tags(p.get("description", "")))[:250]
                source = html.escape(strip_html_tags(p.get("source", "")))
                category = html.escape(strip_html_tags(p.get("category", "")))
                
                # Format tags (ensure they are clean)
                stars_tag = f'<span class="tag">⭐ {p["extra"].get("stars", 0)}</span>' if p.get("extra") and p["extra"].get("stars") else ''
                lang_raw = str(p["extra"].get("language", ""))
                lang_clean = html.escape(strip_html_tags(lang_raw))
                lang_tag = f'<span class="tag">🌐 {lang_clean}</span>' if lang_raw and lang_raw != "None" else ''
                
                # HTML Card - constructed as a single line to avoid markdown parser issues
                # and ensuring all dynamic parts are cleaned
                card_html = (
                    f'<div class="project-card">'
                    f'<div class="project-header">'
                    f'<a href="{p.get("url", "#")}" target="_blank" class="project-name">{name}</a>'
                    f'<span class="project-score-badge {badge_class}">{score:.0f} PTS</span>'
                    f'</div>'
                    f'<div class="project-desc">{desc}...</div>'
                    f'<div class="project-footer">'
                    f'<span class="tag tag-source">{source}</span>'
                    f'<span class="tag">{category}</span>'
                    f'{stars_tag}{lang_tag}'
                    f'</div>'
                    f'</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

    with tab1:
        display_tab(filtered, "No projects discovered yet. Run a collection first!")

    with tab2:
        promising_list = [p for p in filtered if p.get("score", 0) >= 70]
        display_tab(promising_list, "No projects scored ≥ 70 yet")

    with tab3:
        github_list = [p for p in filtered if p.get("category") == "github"]
        display_tab(github_list, "No GitHub repos discovered")

    with tab4:
        hackathon_list = [p for p in filtered if p.get("category") == "hackathon"]
        display_tab(hackathon_list, "No hackathon submissions found")

    with tab5:
        funding_list = [p for p in filtered if p.get("category") == "funding"]
        display_tab(funding_list, "No funding rounds found")

    with tab6:
        social_list = [p for p in filtered if p.get("category") == "social_signal"]
        display_tab(social_list, "No Twitter/Nitter signals collected")


if __name__ == "__main__":
    main()
