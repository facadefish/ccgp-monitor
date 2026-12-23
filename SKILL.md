---
name: ccgp-monitor
description: |
  Monitor Chinese government procurement announcements (ccgp.gov.cn) with keyword filtering and opportunity scoring.
  Automatically crawls bid/bid-win/contract notices from national and regional levels, scores them on a 6-dimension
  100-point scale (keyword match, budget range, region priority, time urgency, purchaser quality, competition).
  Exports to CSV, SQLite, or Feishu Bitable. Works with any AI agent (Hermes, Claude, Codex, etc.).
  
  Trigger phrases (CN): 政府采购监控, 招投标, 采购公告, CCGP, 商机采集, 招标监控
  Trigger phrases (EN): government procurement, bidding monitor, procurement tracking, CCGP crawler
---

> **Status note (2026-12-23):** This is the original design brief, not a report of current capability. The crawler described below is not implemented; only `filter.py`'s six-dimension scoring stage exists and is unit-tested. See [README.md](README.md) and [docs/STATUS.md](docs/STATUS.md) for the current state.

# CCGP Monitor — Chinese Government Procurement Crawler

## What It Does

Fully automated crawler for [ccgp.gov.cn](https://www.ccgp.gov.cn) (中国政府采购网), covering 6 notice types:

| Code | Name | Scope |
|------|------|-------|
| `gkzb` | Bidding Notice | National |
| `zbgg` | Bid-Win Notice | National |
| `cjgg` | Contract Notice | National |
| `df_gkzb` | Bidding Notice | Regional |
| `df_zbgg` | Bid-Win Notice | Regional |
| `df_cjgg` | Contract Notice | Regional |

Plus optional Zhejiang province (zfcg.czt.zj.gov.cn) support.

## Quick Start

```bash
# 1. Clone and setup
git clone https://github.com/facadefish/ccgp-monitor.git
cd ccgp-monitor
bash scripts/setup.sh

# 2. Run (default: 5 pages per type)
source scripts/venv/bin/activate
python3 scripts/ccgp_monitor/main.py --pages 5 --details 3

# 3. Export to CSV
python3 scripts/ccgp_monitor/export_dataset.py
```

## Configuration

Edit `profile.yaml` to customize:

- **keywords**: List of monitoring keywords (Chinese)
- **scoring.main_keywords**: High-relevance keywords (+15 pts each)
- **scoring.priority_regions**: Region tiers for scoring
- **scoring.budget_ranges**: Budget ranges for scoring

## Opportunity Scoring (6 Dimensions, 100 pts)

| Dimension | Max | Logic |
|-----------|-----|-------|
| Keyword Match | 25 | Main keyword ×15, broad ×8 |
| Budget Range | 20 | Optimal 50-500万=20pts |
| Region Priority | 20 | Tier1=20, Tier2=15, Tier3=12 |
| Time Urgency | 15 | ≤7 days=15, ≤14=12 |
| Purchaser Quality | 10 | Water/Housing=10, Gov=7 |
| Competition | 10 | Neutral 5 (future: dynamic) |

**Levels**: 🔥 High Priority (≥70) | ⭐ Follow Up (≥50) | 📌 Watch (≥30) | ⬜ Skip (<30)

## Compliance

**Must follow — violation causes IP ban:**

- List page interval ≥ 5 seconds, detail page ≥ 3 seconds
- Stop immediately on rate limit (429/403), wait 30 minutes
- No proxy rotation, no CAPTCHA cracking
- When robots.txt unavailable, use most conservative strategy

## Output

- **SQLite**: `scripts/ccgp_monitor/data/ccgp.db`
- **JSON**: `scripts/ccgp_monitor/output/ccgp_result_YYYY-MM-DD.json`
- **CSV**: `scripts/ccgp_monitor/output/ccgp_dataset.csv`
- **Feishu Bitable** (optional): `python3 scripts/ccgp_monitor/sync_to_feishu.py`

## Directory Structure

```
ccgp-monitor/
├── SKILL.md                    # This file — agent skill definition
├── README.md                   # GitHub landing page
├── LICENSE                     # MIT
├── requirements.txt            # Python dependencies
├── profile.yaml                # User configuration
├── scripts/
│   ├── setup.sh                # One-click environment setup
│   └── ccgp_monitor/
│       ├── main.py             # Main crawler entry point
│       ├── config.py           # Configuration (reads profile.yaml)
│       ├── scraper.py          # HTTP crawler with rate limiting
│       ├── parser.py           # HTML → structured data (regex-based)
│       ├── filter.py           # Keyword filter + scoring engine
│       ├── storage.py          # SQLite read/write
│       ├── reporter.py         # Terminal report + JSON export
│       ├── export_dataset.py   # CSV dataset export
│       ├── zj_crawler.py       # Zhejiang province API crawler
│       └── sync_to_feishu.py   # Feishu Bitable sync (template)
└── profiles/
    └── water-full.yaml         # Example: full water-sector config
