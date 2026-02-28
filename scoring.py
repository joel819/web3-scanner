"""
scoring.py — Score each discovered project on a 0–100 scale.
Factors: recency (30%), activity (25%), repo quality (25%), buzz (20%).
"""

from datetime import datetime, timezone
from collections import Counter
from utils import days_ago
from config import SCORING_WEIGHTS


def _score_recency(project: dict) -> float:
    """Score 0–100 based on how recently the project was found (max 7 days)."""
    age = days_ago(project.get("timestamp", ""))
    if age <= 1:
        return 100
    if age <= 3:
        return 80
    if age <= 5:
        return 60
    if age <= 7:
        return 40
    return max(0, 20 - age)


def _score_activity(project: dict) -> float:
    """Score 0–100 based on activity signals (commits, stars, forks, social)."""
    extra = project.get("extra", {})
    score = 0

    # GitHub signals
    stars = extra.get("stars", 0) or 0
    forks = extra.get("forks", 0) or 0
    if stars > 100:
        score += 40
    elif stars > 20:
        score += 30
    elif stars > 5:
        score += 20
    elif stars > 0:
        score += 10

    if forks > 10:
        score += 20
    elif forks > 3:
        score += 15
    elif forks > 0:
        score += 10

    # Funding signals
    amount = extra.get("amount", 0)
    if amount:
        try:
            amount = float(str(amount).replace(",", "").replace("$", ""))
            if amount > 10_000_000:
                score += 40
            elif amount > 1_000_000:
                score += 30
            elif amount > 100_000:
                score += 20
            elif amount > 0:
                score += 10
        except (ValueError, TypeError):
            pass

    # Social signals (twitter mentions)
    if project.get("source") == "Twitter/Nitter":
        score += 15

    # Has a description
    if len(project.get("description", "")) > 50:
        score += 10

    return min(100, score)


def _score_repo_quality(project: dict) -> float:
    """Score 0–100 based on repository quality indicators."""
    extra = project.get("extra", {})
    score = 0

    # Has GitHub URL
    if project.get("github_url"):
        score += 20

    # Language present
    language = extra.get("language", "")
    if language:
        score += 15
        # Popular Web3 languages get a bonus
        if language.lower() in ("rust", "solidity", "move", "typescript", "python"):
            score += 10

    # Topics
    topics = extra.get("topics", [])
    if topics and len(topics) > 2:
        score += 15
    elif topics:
        score += 10

    # Description quality
    desc = project.get("description", "")
    if len(desc) > 100:
        score += 20
    elif len(desc) > 50:
        score += 15
    elif len(desc) > 20:
        score += 10

    # Star bonus
    stars = extra.get("stars", 0) or 0
    if stars > 50:
        score += 20
    elif stars > 10:
        score += 15
    elif stars > 0:
        score += 10

    return min(100, score)


def _score_buzz(project: dict, all_projects: list[dict]) -> float:
    """Score 0–100 based on cross-source mentions."""
    name = project.get("name", "").lower().strip()
    if not name or name == "unknown":
        return 10

    # Count how many different sources mention a similar name
    sources = set()
    for p in all_projects:
        other_name = p.get("name", "").lower().strip()
        if not other_name:
            continue
        # Check name overlap
        if (name in other_name or other_name in name or
                _name_similarity(name, other_name) > 0.6):
            sources.add(p.get("source", ""))

    source_count = len(sources)
    if source_count >= 4:
        return 100
    if source_count >= 3:
        return 80
    if source_count >= 2:
        return 60
    return 20


def _name_similarity(a: str, b: str) -> float:
    """Simple word-overlap similarity between two names."""
    words_a = set(a.lower().split())
    words_b = set(b.lower().split())
    if not words_a or not words_b:
        return 0
    intersection = words_a & words_b
    union = words_a | words_b
    return len(intersection) / len(union)


def score_projects(projects: list[dict]) -> list[dict]:
    """
    Score a list of projects and add 'score' + 'score_breakdown' fields.
    Returns sorted list (highest score first).
    """
    weights = SCORING_WEIGHTS
    scored = []

    for p in projects:
        recency = _score_recency(p)
        activity = _score_activity(p)
        quality = _score_repo_quality(p)
        buzz = _score_buzz(p, projects)

        total = (
            recency * weights["recency"] +
            activity * weights["activity"] +
            quality * weights["repo_quality"] +
            buzz * weights["buzz"]
        )
        total = round(min(100, max(0, total)), 1)

        p["score"] = total
        p["score_breakdown"] = {
            "recency": round(recency, 1),
            "activity": round(activity, 1),
            "repo_quality": round(quality, 1),
            "buzz": round(buzz, 1),
        }
        scored.append(p)

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored
