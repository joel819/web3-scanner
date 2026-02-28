"""
email_alert.py — Send a daily HTML email digest summarizing discovered projects.
Uses Gmail SMTP (free).
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone
from config import EMAIL_ADDRESS, EMAIL_PASSWORD, EMAIL_RECIPIENT, SMTP_SERVER, SMTP_PORT


def _build_project_row(rank: int, p: dict) -> str:
    """Build an HTML table row for a project."""
    score = p.get("score", 0)
    name = p.get("name", "Unknown")
    source = p.get("source", "")
    desc = p.get("description", "")[:150]
    url = p.get("url", "#")
    github = p.get("github_url", "")

    score_color = "#22c55e" if score >= 70 else "#eab308" if score >= 40 else "#94a3b8"

    github_link = f'<a href="{github}" style="color:#6366f1">GitHub</a>' if github else "–"

    return f"""
    <tr style="border-bottom: 1px solid #e2e8f0;">
        <td style="padding:12px 8px; font-weight:bold; color:#1e293b;">{rank}</td>
        <td style="padding:12px 8px;">
            <a href="{url}" style="color:#3b82f6; text-decoration:none; font-weight:600;">{name}</a>
            <div style="font-size:12px; color:#64748b; margin-top:4px;">{desc}</div>
        </td>
        <td style="padding:12px 8px; text-align:center;">
            <span style="background:{score_color}; color:#fff; padding:3px 10px; border-radius:12px; font-size:13px; font-weight:600;">{score}</span>
        </td>
        <td style="padding:12px 8px; color:#64748b; font-size:13px;">{source}</td>
        <td style="padding:12px 8px; text-align:center; font-size:13px;">{github_link}</td>
    </tr>"""


def build_email_html(projects: list[dict], top_n: int = 20) -> str:
    """Build a complete HTML email body."""
    now = datetime.now(timezone.utc).strftime("%B %d, %Y")
    rows = ""
    for i, p in enumerate(projects[:top_n], 1):
        rows += _build_project_row(i, p)

    # Category summary
    categories = {}
    for p in projects:
        cat = p.get("category", "other")
        categories[cat] = categories.get(cat, 0) + 1

    summary_items = " | ".join(f"<strong>{cat.title()}</strong>: {count}" for cat, count in categories.items())

    return f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="UTF-8"></head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#f8fafc; margin:0; padding:0;">
        <div style="max-width:700px; margin:0 auto; background:#ffffff; border-radius:12px; overflow:hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.07);">
            <!-- Header -->
            <div style="background: linear-gradient(135deg, #6366f1, #8b5cf6); padding:32px 24px; text-align:center;">
                <h1 style="color:#fff; margin:0; font-size:24px;">🚀 Web3 Project Discovery</h1>
                <p style="color:rgba(255,255,255,0.85); margin:8px 0 0 0; font-size:14px;">Daily Digest — {now}</p>
            </div>

            <!-- Stats bar -->
            <div style="background:#f1f5f9; padding:12px 24px; font-size:13px; color:#475569;">
                📊 {len(projects)} projects discovered | {summary_items}
            </div>

            <!-- Table -->
            <div style="padding:16px;">
                <table style="width:100%; border-collapse:collapse;">
                    <thead>
                        <tr style="background:#f8fafc; border-bottom:2px solid #e2e8f0;">
                            <th style="padding:10px 8px; text-align:left; color:#64748b; font-size:12px;">#</th>
                            <th style="padding:10px 8px; text-align:left; color:#64748b; font-size:12px;">PROJECT</th>
                            <th style="padding:10px 8px; text-align:center; color:#64748b; font-size:12px;">SCORE</th>
                            <th style="padding:10px 8px; text-align:left; color:#64748b; font-size:12px;">SOURCE</th>
                            <th style="padding:10px 8px; text-align:center; color:#64748b; font-size:12px;">CODE</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </div>

            <!-- Footer -->
            <div style="background:#f8fafc; padding:16px 24px; text-align:center; font-size:12px; color:#94a3b8; border-top:1px solid #e2e8f0;">
                🤖 Automated by Web3 Discovery Bot | All data from free, public sources
            </div>
        </div>
    </body>
    </html>
    """


def send_email_digest(projects: list[dict], top_n: int = 20) -> bool:
    """Send an HTML email digest. Returns True on success."""
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD or not EMAIL_RECIPIENT:
        print("  ⚠ Email not configured — set EMAIL_ADDRESS, EMAIL_PASSWORD, EMAIL_RECIPIENT in .env")
        return False

    if not projects:
        print("  ⚠ No projects to email")
        return False

    print(f"  📧 Sending email digest to {EMAIL_RECIPIENT} …")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🚀 Web3 Discovery — {len(projects)} New Projects Found"
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = EMAIL_RECIPIENT

    html_body = build_email_html(projects, top_n)
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        print("  ✅ Email digest sent!")
        return True
    except Exception as e:
        print(f"  ❌ Email send error: {e}")
        return False
