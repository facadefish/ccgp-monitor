"""Tests for the configuration loader (config.py + profile.yaml)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ccgp_monitor import config  # noqa: E402


def test_notice_types_cover_the_six_documented_codes():
    assert list(config.NOTICE_TYPES) == ["gkzb", "zbgg", "cjgg", "df_gkzb", "df_zbgg", "df_cjgg"]
    for code, meta in config.NOTICE_TYPES.items():
        assert meta["name"]
        assert meta["list_url"].startswith("https://www.ccgp.gov.cn/")
        assert "{page}" in meta["page_pattern"]
        assert meta["source"]


def test_profile_is_loaded_over_defaults():
    assert "智慧水务" in config.DEFAULT_KEYWORDS
    assert len(config.DEFAULT_KEYWORDS) == 13

    scoring = config.SCORING_CONFIG
    for key in ("main_keywords", "broad_keywords", "priority_regions",
                "budget_ranges", "industry_purchasers", "gov_purchasers"):
        assert key in scoring
    assert scoring["priority_regions"]["tier1"] == ["浙江"]
    assert list(scoring["budget_ranges"]["optimal"]) == [50, 500]


def test_rate_limit_defaults_are_conservative():
    assert config.LIST_PAGE_INTERVAL >= 5
    assert config.DETAIL_PAGE_INTERVAL >= 3
    assert config.REQUEST_TIMEOUT == 30
    assert config.MAX_PAGES == 5
    assert config.MAX_DETAIL_PAGES == 3


def test_db_schema_declares_projects_and_keywords():
    schema = config.DB_SCHEMA.lower()
    assert "create table if not exists projects" in schema
    assert "create table if not exists keywords" in schema
    assert "relevance_score" in schema
