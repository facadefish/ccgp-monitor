# -*- coding: utf-8 -*-
"""Keyword filtering and six-dimension opportunity scoring.

This module implements the scoring model described in README.md and SKILL.md
(a 100-point, six-dimension model):

    keyword match      25   main keyword 15 pts each, broad keyword 8 pts each
    budget range       20   optimal 50-500 万元 = 20, good 15, large 10
    region priority    20   tier1 = 20, tier2 = 15, tier3 = 12
    time urgency       15   deadline <= 7 days = 15, <= 14 days = 12
    purchaser quality  10   industry purchaser = 10, government purchaser = 7
    competition        10   neutral 5 for now (no dynamic model yet)

Only the scoring stage is implemented.  Fetching, parsing and storing
notices remain placeholders (see docs/STATUS.md).  The functions here are
pure: no network access, no database writes, and no clock reads when
``now`` is passed explicitly.
"""

from __future__ import annotations

import re
from datetime import date, datetime

# Rule constants, transcribed from SKILL.md and the comments in profile.yaml.
KEYWORD_MAX = 25
MAIN_KEYWORD_POINTS = 15
BROAD_KEYWORD_POINTS = 8
BROAD_KEYWORD_CAP = 16

BUDGET_POINTS = {"optimal": 20, "good": 15, "large": 10}
REGION_TIER_POINTS = {"tier1": 20, "tier2": 15, "tier3": 12}
URGENCY_POINTS = ((7, 15), (14, 12))
INDUSTRY_PURCHASER_POINTS = 10
GOV_PURCHASER_POINTS = 7
COMPETITION_NEUTRAL = 5

LEVEL_LABELS = {
    "high": "🔥 高度关注",
    "follow_up": "⭐ 值得跟进",
    "watch": "📌 一般关注",
    "skip": "⬜ 可忽略",
}

_NUMBER_RE = re.compile(r"-?\d+(?:\.\d+)?")


def _text(value) -> str:
    return "" if value is None else str(value)


def keyword_score(text, scoring):
    """Return ``(points, matched_keywords)`` for the keyword-match dimension.

    Main keywords score 15 points each (capped at 25), broad keywords 8
    points each (capped at 16), and the whole dimension is capped at 25.
    Text already covered by a matched main keyword is masked before broad
    keywords are counted, so "智慧水务" does not also score "水务".
    """
    text = _text(text)

    main = []
    for word in scoring.get("main_keywords") or []:
        word = str(word)
        if word and word in text and word not in main:
            main.append(word)

    masked = text
    for word in main:
        masked = masked.replace(word, " ")

    broad = []
    for word in scoring.get("broad_keywords") or []:
        word = str(word)
        if word and word in masked and word not in broad:
            broad.append(word)

    main_points = min(KEYWORD_MAX, MAIN_KEYWORD_POINTS * len(main))
    broad_points = min(BROAD_KEYWORD_CAP, BROAD_KEYWORD_POINTS * len(broad))
    return min(KEYWORD_MAX, main_points + broad_points), main + broad


def _to_number(value):
    """Parse a budget-like value (number or '280万元' string) to float."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = _text(value).replace(",", "").replace("，", "")
    match = _NUMBER_RE.search(cleaned)
    return float(match.group(0)) if match else None


def budget_score(budget, scoring):
    """Return the budget-range component (0-20).

    Bands are checked in order (optimal, good, large); a value on a shared
    boundary (e.g. 500) is scored by the earlier band.
    """
    value = _to_number(budget)
    if value is None:
        return 0
    bands = scoring.get("budget_ranges") or {}
    for name in ("optimal", "good", "large"):
        band = bands.get(name)
        if not band or len(band) < 2:
            continue
        if band[0] <= value <= band[1]:
            return BUDGET_POINTS[name]
    return 0


def region_score(region, scoring):
    """Return the region-priority component (0-20) by substring match."""
    text = _text(region)
    tiers = scoring.get("priority_regions") or {}
    for tier in ("tier1", "tier2", "tier3"):
        for name in tiers.get(tier) or []:
            if str(name) and str(name) in text:
                return REGION_TIER_POINTS[tier]
    return 0


def _parse_datetime(value):
    """Best-effort parse of the date formats ccgp notices use."""
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day)
    text = _text(value).strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        pass
    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d",
        "%Y年%m月%d日",
    ):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def urgency_score(deadline, now=None):
    """Return the time-urgency component (0-15) from the bid deadline.

    <= 7 days scores 15, <= 14 days scores 12, an expired/unparseable
    deadline scores 0.  Pass ``now`` for deterministic tests.
    """
    parsed = _parse_datetime(deadline)
    if parsed is None:
        return 0
    if now is None:
        now = datetime.now(parsed.tzinfo) if parsed.tzinfo else datetime.now()
    elif isinstance(now, date) and not isinstance(now, datetime):
        now = datetime(now.year, now.month, now.day)
    elif not isinstance(now, datetime):
        now = _parse_datetime(now)
        if now is None:
            return 0
    if parsed.tzinfo is not None and now.tzinfo is None:
        now = now.replace(tzinfo=parsed.tzinfo)
    elif parsed.tzinfo is None and now.tzinfo is not None:
        now = now.replace(tzinfo=None)
    days = (parsed - now).total_seconds() / 86400.0
    if days < 0:
        return 0
    for limit, points in URGENCY_POINTS:
        if days <= limit:
            return points
    return 0


def purchaser_score(purchaser, scoring):
    """Return the purchaser-quality component (0-10)."""
    text = _text(purchaser)
    for name in scoring.get("industry_purchasers") or []:
        if str(name) and str(name) in text:
            return INDUSTRY_PURCHASER_POINTS
    for name in scoring.get("gov_purchasers") or []:
        if str(name) and str(name) in text:
            return GOV_PURCHASER_POINTS
    return 0


def competition_score():
    """Return the competition component: neutral 5, as the design specifies."""
    return COMPETITION_NEUTRAL


def classify_level(score):
    """Map a total score to its action-level code."""
    if score >= 70:
        return "high"
    if score >= 50:
        return "follow_up"
    if score >= 30:
        return "watch"
    return "skip"


def _default_scoring():
    """Load ``SCORING_CONFIG`` from config.py (kept lazy: needs PyYAML)."""
    try:
        from . import config
    except ImportError:
        import config
    return config.SCORING_CONFIG


def score_project(project, scoring=None, now=None):
    """Score one notice dict and return its full breakdown.

    Read keys (all optional): ``title``, ``description``, ``budget``,
    ``region``, ``bid_deadline``, ``purchaser``.

    Returns a dict with ``relevance_score`` (float, 0-95 with the neutral
    competition default), ``opportunity_level`` (a level code), its display
    ``opportunity_label``, the six-part ``breakdown``, ``matched_keywords``
    and human-readable ``reasons``.
    """
    if scoring is None:
        scoring = _default_scoring()

    text = " ".join([_text(project.get("title")), _text(project.get("description"))])
    keyword_points, matched = keyword_score(text, scoring)

    breakdown = {
        "keyword": keyword_points,
        "budget": budget_score(project.get("budget"), scoring),
        "region": region_score(project.get("region"), scoring),
        "urgency": urgency_score(project.get("bid_deadline"), now=now),
        "purchaser": purchaser_score(project.get("purchaser"), scoring),
        "competition": competition_score(),
    }
    total = sum(breakdown.values())
    level = classify_level(total)

    reasons = []
    if matched:
        reasons.append("命中关键词：" + "、".join(matched))
    if breakdown["budget"]:
        reasons.append("预算 %s 万元" % project.get("budget"))
    if breakdown["region"]:
        reasons.append("重点区域：" + _text(project.get("region")))
    if breakdown["urgency"]:
        reasons.append("截止 %s" % project.get("bid_deadline"))
    if breakdown["purchaser"]:
        reasons.append("采购人相关：" + _text(project.get("purchaser")))

    return {
        "relevance_score": float(total),
        "opportunity_level": level,
        "opportunity_label": LEVEL_LABELS[level],
        "breakdown": breakdown,
        "matched_keywords": matched,
        "reasons": reasons,
    }
