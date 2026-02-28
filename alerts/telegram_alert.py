"""
telegram_alert.py — Send top project alerts via Telegram bot.
"""

import asyncio
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def _format_project(rank: int, p: dict) -> str:
    """Format a single project for Telegram message."""
    score = p.get("score", 0)
    name = p.get("name", "Unknown")
    source = p.get("source", "")
    desc = p.get("description", "")[:120]
    url = p.get("url", "")
    github = p.get("github_url", "")

    lines = [f"*{rank}. {name}* (Score: {score})"]
    if source:
        lines.append(f"📡 Source: {source}")
    if desc:
        lines.append(f"📝 {desc}")
    if url:
        lines.append(f"🔗 [Link]({url})")
    if github:
        lines.append(f"💻 [GitHub]({github})")
    return "\n".join(lines)


def format_telegram_message(projects: list[dict], top_n: int = 5) -> str:
    """Build the full Telegram alert message."""
    header = "🚀 *Web3 Project Discovery — Daily Top Projects*\n"
    header += f"📅 Top {min(top_n, len(projects))} projects discovered today:\n"
    header += "─" * 30 + "\n\n"

    body = []
    for i, p in enumerate(projects[:top_n], 1):
        body.append(_format_project(i, p))

    footer = "\n\n─" * 1
    footer += "\n🤖 _Sent by Web3 Discovery Bot_"

    return header + "\n\n".join(body) + footer


async def _send_telegram_async(message: str) -> bool:
    """Send message via Telegram Bot API."""
    try:
        from telegram import Bot
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=message,
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )
        return True
    except ImportError:
        # Fallback: use requests directly
        import requests
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }
        resp = requests.post(url, json=payload, timeout=15)
        return resp.status_code == 200
    except Exception as e:
        print(f"  ⚠ Telegram send error: {e}")
        return False


def send_telegram_alert(projects: list[dict], top_n: int = 5) -> bool:
    """Send top projects as a Telegram alert. Returns True on success."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("  ⚠ Telegram not configured — set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        return False

    if not projects:
        print("  ⚠ No projects to send")
        return False

    message = format_telegram_message(projects, top_n)
    print(f"  📤 Sending Telegram alert for top {min(top_n, len(projects))} projects …")

    try:
        result = asyncio.run(_send_telegram_async(message))
    except RuntimeError:
        # Event loop already running (e.g., inside Jupyter / Streamlit)
        loop = asyncio.new_event_loop()
        result = loop.run_until_complete(_send_telegram_async(message))
        loop.close()

    if result:
        print("  ✅ Telegram alert sent!")
    else:
        print("  ❌ Telegram alert failed")
    return result
