"""
config.py — Central configuration for the Web3 Project Discovery Tool.
Loads environment variables and defines constants.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Telegram ──────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# ── Email ─────────────────────────────────────────────────────────────
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", "")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# ── GitHub ────────────────────────────────────────────────────────────
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

# ── Search Keywords ───────────────────────────────────────────────────
GITHUB_KEYWORDS = [
    "solana", "token", "protocol", "rpc", "defi",
    "nft", "airdrop", "dex", "liquid staking",
]

TWITTER_SEARCH_PHRASES = [
    "we're building",
    "testnet live",
    "launching soon",
    "introducing our project",
    "devnet",
    "protocol",
    "smart contract live",
]

# ── Scoring Weights (must sum to 1.0) ────────────────────────────────
SCORING_WEIGHTS = {
    "recency": 0.30,
    "activity": 0.25,
    "repo_quality": 0.25,
    "buzz": 0.20,
}

# ── Request Defaults ─────────────────────────────────────────────────
REQUEST_TIMEOUT = 15  # seconds
MAX_RETRIES = 3
USER_AGENTS = [
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
]

# ── Paths ─────────────────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.json")
