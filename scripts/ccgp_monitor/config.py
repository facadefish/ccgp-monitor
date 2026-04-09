# -*- coding: utf-8 -*-
"""
Configuration: keywords, request parameters, intervals, scoring weights.
All user-specific settings can be overridden via profile.yaml or environment variables.
"""

import os
import yaml

# ============================================================
# Path Configuration
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DB_PATH = os.path.join(DATA_DIR, "ccgp.db")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# Profile Loader (optional profile.yaml override)
# ============================================================
def _load_profile():
    """Load profile.yaml if exists, otherwise return empty dict."""
    profile_path = os.path.join(BASE_DIR, "..", "..", "profile.yaml")
    if os.path.exists(profile_path):
        with open(profile_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}

PROFILE = _load_profile()

# ============================================================
# Target URL Configuration
# ============================================================
BASE_URL = "https://www.ccgp.gov.cn"

NOTICE_TYPES = {
    "gkzb": {
        "name": "招标公告",
        "list_url": "https://www.ccgp.gov.cn/cggg/zygg/gkzb/index.htm",
        "page_pattern": "https://www.ccgp.gov.cn/cggg/zygg/gkzb/index_{page}.htm",
        "source": "中国政府采购网"
    },
    "zbgg": {
        "name": "中标公告",
        "list_url": "https://www.ccgp.gov.cn/cggg/zygg/zbgg/index.htm",
        "page_pattern": "https://www.ccgp.gov.cn/cggg/zygg/zbgg/index_{page}.htm",
        "source": "中国政府采购网"
    },
    "cjgg": {
        "name": "成交公告",
        "list_url": "https://www.ccgp.gov.cn/cggg/zygg/cjgg/index.htm",
        "page_pattern": "https://www.ccgp.gov.cn/cggg/zygg/cjgg/index_{page}.htm",
        "source": "中国政府采购网"
    },
    "df_gkzb": {
        "name": "地方招标公告",
        "list_url": "https://www.ccgp.gov.cn/cggg/dfgg/gkzb/index.htm",
        "page_pattern": "https://www.ccgp.gov.cn/cggg/dfgg/gkzb/index_{page}.htm",
        "source": "中国政府采购网（地方）"
    },
    "df_zbgg": {
        "name": "地方中标公告",
        "list_url": "https://www.ccgp.gov.cn/cggg/dfgg/zbgg/index.htm",
        "page_pattern": "https://www.ccgp.gov.cn/cggg/dfgg/zbgg/index_{page}.htm",
        "source": "中国政府采购网（地方）"
    },
    "df_cjgg": {
        "name": "地方成交公告",
        "list_url": "https://www.ccgp.gov.cn/cggg/dfgg/cjgg/index.htm",
        "page_pattern": "https://www.ccgp.gov.cn/cggg/dfgg/cjgg/index_{page}.htm",
        "source": "中国政府采购网（地方）"
    }
}

# ============================================================
# Keyword Configuration (override via profile.yaml)
# ============================================================
_DEFAULT_KEYWORDS = [
    "智慧水务", "管网改造", "排口治理", "河道治理",
    "供水管网", "排水", "水质监测", "管网漏损",
    "污水处理", "供水", "管网", "水务", "节水",
]

DEFAULT_KEYWORDS = PROFILE.get("keywords", _DEFAULT_KEYWORDS)

# ============================================================
# Request Configuration
# ============================================================
REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.ccgp.gov.cn/",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

# ============================================================
# Rate Limiting (compliance-critical, do NOT lower)
# ============================================================
LIST_PAGE_INTERVAL = 5.0    # seconds between list page requests (≥5)
DETAIL_PAGE_INTERVAL = 3.0  # seconds between detail page requests (≥3)
RATE_LIMIT_WAIT = 1800      # wait time after rate limit detection (30 min)

REQUEST_TIMEOUT = 30
MAX_PAGES = 5
MAX_DETAIL_PAGES = 3

RATE_LIMIT_KEYWORDS = [
    "频繁访问", "访问频率", "请稍后再试",
    "操作过于频繁", "系统繁忙",
]

# ============================================================
# Database Schema
# ============================================================
DB_SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT UNIQUE,
    title TEXT NOT NULL,
    url TEXT,
    notice_type TEXT,
    source TEXT DEFAULT '中国政府采购网',
    publish_time TEXT,
    region TEXT,
    purchaser TEXT,
    project_code TEXT,
    budget REAL,
    max_price REAL,
    purchaser_contact TEXT,
    agency TEXT,
    agency_contact TEXT,
    bid_deadline TEXT,
    open_bid_time TEXT,
    description TEXT,
    matched_keywords TEXT,
    relevance_score REAL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS keywords (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT NOT NULL UNIQUE,
    weight REAL DEFAULT 1.0,
    category TEXT,
    active INTEGER DEFAULT 1
);
"""

# ============================================================
# Scoring Configuration (override via profile.yaml)
# ============================================================
_DEFAULT_SCORING = {
    "main_keywords": ["智慧水务", "管网改造", "排口治理", "排口智能化", "河道治理"],
    "broad_keywords": ["供水管网", "排水", "水质监测", "管网漏损", "污水处理",
                       "供水", "管网", "水务", "节水", "水质提升"],
    "priority_regions": {
        "tier1": ["浙江"],
        "tier2": ["上海", "江苏", "安徽"],
        "tier3": ["山东", "福建", "江西"],
    },
    "budget_ranges": {
        "optimal": (50, 500),
        "good": (500, 2000),
        "large": (2000, 5000),
    },
    "industry_purchasers": ["水利", "水务", "住建", "城管", "生态环境"],
    "gov_purchasers": ["政府", "局", "厅", "委"],
}

SCORING_CONFIG = PROFILE.get("scoring", _DEFAULT_SCORING)

LOG_LEVEL = "INFO"
