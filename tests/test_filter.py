"""Offline unit tests for the six-dimension scoring module (filter.py)."""

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ccgp_monitor import config  # noqa: E402
from ccgp_monitor import filter as scoring  # noqa: E402

SCORING = config.SCORING_CONFIG
NOW = datetime(2026, 4, 1, 12, 0, 0)


def test_keyword_match_main_and_broad():
    points, matched = scoring.keyword_score("某市智慧水务平台建设项目", SCORING)
    assert points == 15
    assert matched == ["智慧水务"]


def test_keyword_match_masks_main_hits_before_counting_broad():
    # "智慧水务" also contains the broad word "水务": it must not double count.
    points, matched = scoring.keyword_score("智慧水务", SCORING)
    assert points == 15
    assert matched == ["智慧水务"]


def test_keyword_match_is_capped_at_25():
    points, matched = scoring.keyword_score("智慧水务管网改造项目", SCORING)
    assert points == 25
    assert set(matched) == {"智慧水务", "管网改造"}


def test_keyword_match_broad_cap_is_16():
    text = "水质监测与管网漏损及污水处理"
    points, matched = scoring.keyword_score(text, SCORING)
    assert points == 16
    assert "水质监测" in matched


def test_keyword_match_empty_text_scores_zero():
    assert scoring.keyword_score("", SCORING) == (0, [])


def test_budget_range_bands_and_boundaries():
    assert scoring.budget_score(50, SCORING) == 20
    assert scoring.budget_score(280, SCORING) == 20
    assert scoring.budget_score(500, SCORING) == 20  # shared boundary: optimal wins
    assert scoring.budget_score(501, SCORING) == 15
    assert scoring.budget_score(2000, SCORING) == 15
    assert scoring.budget_score(2001, SCORING) == 10
    assert scoring.budget_score(5000, SCORING) == 10
    assert scoring.budget_score(5001, SCORING) == 0
    assert scoring.budget_score(49, SCORING) == 0
    assert scoring.budget_score(None, SCORING) == 0


def test_budget_accepts_numeric_strings():
    assert scoring.budget_score("280", SCORING) == 20
    assert scoring.budget_score("280万元", SCORING) == 20


def test_region_tiers():
    assert scoring.region_score("浙江省杭州市", SCORING) == 20
    assert scoring.region_score("上海市浦东新区", SCORING) == 15
    assert scoring.region_score("山东省青岛市", SCORING) == 12
    assert scoring.region_score("广东省深圳市", SCORING) == 0
    assert scoring.region_score(None, SCORING) == 0


def test_urgency_brackets():
    assert scoring.urgency_score("2026-04-08 12:00:00", NOW) == 15  # exactly 7 days
    assert scoring.urgency_score("2026-04-09 12:00:00", NOW) == 12  # 8 days
    assert scoring.urgency_score("2026-04-15 12:00:00", NOW) == 12  # exactly 14 days
    assert scoring.urgency_score("2026-04-16 12:00:00", NOW) == 0  # 15 days
    assert scoring.urgency_score("2026-03-31 12:00:00", NOW) == 0  # already expired
    assert scoring.urgency_score("2026-04-08", NOW) == 15
    assert scoring.urgency_score("2026/04/08", NOW) == 15
    assert scoring.urgency_score(None, NOW) == 0
    assert scoring.urgency_score("not-a-date", NOW) == 0


def test_purchaser_quality():
    assert scoring.purchaser_score("某市水务局", SCORING) == 10
    assert scoring.purchaser_score("某市水利局", SCORING) == 10
    assert scoring.purchaser_score("某某市人民政府", SCORING) == 7
    assert scoring.purchaser_score("某某有限公司", SCORING) == 0
    assert scoring.purchaser_score(None, SCORING) == 0


def test_competition_is_neutral_five():
    assert scoring.competition_score() == 5


def test_classify_level_thresholds():
    assert scoring.classify_level(70) == "high"
    assert scoring.classify_level(69) == "follow_up"
    assert scoring.classify_level(50) == "follow_up"
    assert scoring.classify_level(49) == "watch"
    assert scoring.classify_level(30) == "watch"
    assert scoring.classify_level(29) == "skip"


def test_score_project_full_breakdown():
    project = {
        "title": "某市智慧水务平台建设项目",
        "description": "",
        "budget": 280,
        "region": "浙江",
        "bid_deadline": "2026-04-08 12:00:00",
        "purchaser": "某市水务局",
    }
    result = scoring.score_project(project, now=NOW)
    assert result["breakdown"] == {
        "keyword": 15,
        "budget": 20,
        "region": 20,
        "urgency": 15,
        "purchaser": 10,
        "competition": 5,
    }
    assert result["relevance_score"] == 85.0
    assert result["opportunity_level"] == "high"
    assert result["opportunity_label"] == "🔥 高度关注"
    assert result["matched_keywords"] == ["智慧水务"]
    assert any("智慧水务" in reason for reason in result["reasons"])


def test_score_project_empty_project_is_skip():
    result = scoring.score_project({}, now=NOW)
    assert result["relevance_score"] == 5.0
    assert result["opportunity_level"] == "skip"
    assert result["matched_keywords"] == []
    assert result["reasons"] == []
