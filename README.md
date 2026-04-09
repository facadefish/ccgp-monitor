# 🏛️ CCGP Monitor

> Chinese Government Procurement (ccgp.gov.cn) crawler with keyword filtering and AI-ready opportunity scoring.

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## ✨ Features

- **6 Notice Types** — National + Regional bidding, bid-win, and contract notices
- **Keyword Filtering** — Match titles and descriptions against customizable keywords
- **Opportunity Scoring** — 6-dimension, 100-point scoring system
- **CSV/JSON Export** — Ready for data analysis or agent consumption
- **Feishu Integration** — Sync to Feishu Bitable (optional)
- **Compliance First** — Built-in rate limiting and anti-ban protection
- **Agent-Agnostic** — Works with any AI agent (Hermes, Claude, Codex, etc.)

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/facadefish/ccgp-monitor.git
cd ccgp-monitor

# Setup (creates venv + installs deps)
bash scripts/setup.sh

# Run crawler
source scripts/venv/bin/activate
python3 scripts/ccgp_monitor/main.py --pages 5 --details 3
```

## 📊 Opportunity Scoring

Every matched notice is scored on 6 dimensions:

| Dimension | Max Score | Description |
|-----------|-----------|-------------|
| 🔑 Keyword Match | 25 | Main keywords ×15 pts, broad keywords ×8 pts |
| 💰 Budget Range | 20 | Optimal 50-500万 = 20 pts |
| 📍 Region Priority | 20 | Configurable tier system (e.g., Zhejiang=20) |
| ⏰ Time Urgency | 15 | Bidding deadline ≤7 days = 15 pts |
| 🏢 Purchaser Quality | 10 | Industry-specific purchasers = 10 pts |
| ⚔️ Competition | 10 | Neutral 5 pts (placeholder for future ML) |

**Action levels:**

| Score | Level | Action |
|-------|-------|--------|
| ≥70 | 🔥 High Priority | Auto-fetch detail page |
| ≥50 | ⭐ Follow Up | Auto-fetch detail page |
| ≥30 | 📌 Watch | List only |
| <30 | ⬜ Skip | List only |

## ⚙️ Configuration

Edit `profile.yaml`:

```yaml
keywords:
  - 智慧水务
  - 管网改造
  - your-keyword-here

scoring:
  main_keywords: [智慧水务, 管网改造]
  priority_regions:
    tier1: ["浙江"]
    tier2: ["上海", "江苏", "安徽"]
  budget_ranges:
    optimal: [50, 500]  # 万元
```

## 📦 Output

| Format | Path | Description |
|--------|------|-------------|
| SQLite | `data/ccgp.db` | Full database with deduplication |
| JSON | `output/ccgp_result_YYYY-MM-DD.json` | Daily report |
| CSV | `output/ccgp_dataset.csv` | Incremental dataset |
| Terminal | stdout | Colored report with scoring |

## 🛡️ Compliance

This tool is designed for **legitimate monitoring** of publicly available government procurement data:

- **Rate limiting**: ≥5s between list pages, ≥3s between detail pages
- **Auto-stop**: Detects anti-crawl keywords and stops immediately
- **No evasion**: No proxy rotation, CAPTCHA cracking, or other countermeasures
- **Conservative**: When robots.txt is unavailable, uses most conservative crawl rate

## 🤖 Agent Integration

This repo doubles as an **agent skill**. The `SKILL.md` file follows the [Anthropic skill standard](https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills):

- Any AI agent that reads `SKILL.md` can understand how to use this tool
- Output JSON can be piped into agent workflows
- Scoring results are structured for agent decision-making

## 📄 CLI Options

```
python3 main.py [OPTIONS]

  --pages N      Max pages per notice type (default: 5, max: 20)
  --details N    Max detail pages per list page (default: 3)
  --keywords KW  Override keywords (comma-separated)
  --type TYPE    Notice types: gkzb,zbgg,cjgg,df_gkzb,df_zbgg,df_cjgg (default: all)
```

## 📁 Project Structure

```
ccgp-monitor/
├── SKILL.md              # Agent skill definition
├── README.md             # This file
├── profile.yaml          # User configuration
├── requirements.txt      # Python deps
├── scripts/
│   ├── setup.sh          # One-click setup
│   └── ccgp_monitor/
│       ├── main.py       # Entry point
│       ├── config.py     # Config loader (reads profile.yaml)
│       ├── scraper.py    # HTTP crawler
│       ├── parser.py     # HTML parser (regex-based)
│       ├── filter.py     # Keyword filter + scoring engine
│       ├── storage.py    # SQLite layer
│       ├── reporter.py   # Report generator
│       ├── export_dataset.py  # CSV export
│       ├── zj_crawler.py      # Zhejiang province API
│       └── sync_to_feishu.py  # Feishu Bitable sync
└── profiles/
    └── water-full.yaml   # Example: water-sector config
```

## License

MIT — see [LICENSE](LICENSE).
