<h1 align="center">CCGP Monitor</h1>

<p align="center"><strong>A design-stage monitor for Chinese government procurement notices (ccgp.gov.cn).</strong><br/>
Keyword filtering and a six-dimension opportunity score — specified here, not yet implemented.</p>

<p align="center">
  <img alt="Status: early skeleton" src="https://img.shields.io/badge/status-early%20skeleton-c2410c?style=flat-square">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2f6f4e?style=flat-square"></a>
  <img alt="Crawler: not implemented" src="https://img.shields.io/badge/crawler-not%20implemented-b91c1c?style=flat-square">
</p>

> [!IMPORTANT]
> **This repository is an early skeleton, not a working crawler.**
> Eight of the ten modules under `scripts/ccgp_monitor/` are placeholder files, and no notice has ever been fetched by this code. The scoring model and CLI below describe the intended design. Do not deploy this expecting a working pipeline.
> See [docs/STATUS.md](docs/STATUS.md) for the file-by-file audit.

## Contents

| Understand it | Run it | Details |
| --- | --- | --- |
| [What exists today](#exists) | [Setup](#setup) | [Module status](#modules) |
| [Intended design](#design) | [Configuration](#config) | [Roadmap](#roadmap) |
| [FAQ](#faq) | | [License](#license) |

<a id="exists"></a>
## What exists today

| Piece | State |
| --- | --- |
| `profile.yaml` configuration schema (keywords, tiers, budget ranges) | Present, with a water-sector example under `profiles/` |
| `config.py` — loads `profile.yaml`, defines notice-type URLs and request intervals | Working |
| `scripts/setup.sh` — creates a venv and installs `requests` / `beautifulsoup4` / `lxml` / `pyyaml` | Working |
| `sync_to_feishu.py` — Feishu Bitable sync template (requires `lark-cli` + tokens) | Present as a template; depends on a database that the crawler never creates yet |
| Crawler, parser, filter/scorer, SQLite storage, reporter, CSV export, Zhejiang crawler | **Placeholders** — 156-byte stub files, no logic |
| `SKILL.md` agent definition | Describes the intended capability; treat it as a design brief, not a status report |

Running the documented CLI does not produce notices, scores, or files; it stops on the placeholder modules.

<a id="design"></a>
## Intended design

The project was scoped around six notice types — national and regional bidding, bid-win and contract notices:

| Code | Intended scope |
| --- | --- |
| `gkzb` / `zbgg` / `cjgg` | National bidding, bid-win, contract |
| `df_gkzb` / `df_zbgg` / `df_cjgg` | Regional bidding, bid-win, contract |

The planned score is a 100-point, six-dimension model:

| Dimension | Max | Intended rule |
| --- | --- | --- |
| Keyword match | 25 | Main keywords ×15, broad keywords ×8 |
| Budget range | 20 | 50–500 万元 scores full marks |
| Region priority | 20 | Tiered regions from `profile.yaml` |
| Time urgency | 15 | Deadline within 7 days |
| Purchaser quality | 10 | Industry-specific purchasers |
| Competition | 10 | Neutral 5 by default (future ML placeholder) |

Intended action levels: ≥70 high priority, ≥50 follow up, ≥30 watch, below 30 skip. None of this runs yet.

<a id="setup"></a>
## Setup

```bash
git clone https://github.com/facadefish/ccgp-monitor.git
cd ccgp-monitor
bash scripts/setup.sh
```

The setup script creates `scripts/venv/` and installs the dependencies listed above. Because the crawler modules are placeholders, treat this as preparing a development environment rather than installing a tool.

If you want to pick the project up: implement `scraper.py` (HTTP + rate limiting), `parser.py` (HTML → records), `filter.py` (keyword matching + scoring), then `storage.py` (SQLite), `reporter.py`, `export_dataset.py`, and finally `main.py` to wire them together. `config.py` already holds the configuration surface those modules should consume.

<a id="config"></a>
## Configuration

`profile.yaml` at the repository root carries keywords and scoring weights:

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

`profiles/water-full.yaml` is a fuller water-sector example. `config.py` reads this file when present and otherwise falls back to its built-in defaults.

<a id="modules"></a>
## Module status

| Path | Bytes | State |
| --- | --- | --- |
| `scripts/ccgp_monitor/config.py` | 6,521 | Working configuration loader |
| `scripts/ccgp_monitor/sync_to_feishu.py` | 5,282 | Template; needs `lark-cli` and a real database |
| `scripts/setup.sh` | — | Working environment bootstrap |
| `main.py`, `scraper.py`, `parser.py`, `filter.py`, `storage.py`, `reporter.py`, `export_dataset.py`, `zj_crawler.py` | 156 each | Placeholder text, no implementation |

The eight placeholders share one Git blob; `docs/STATUS.md` records the hash so the claim is reproducible.

<a id="roadmap"></a>
## Roadmap

1. Implement the crawler → parser → scorer → SQLite path end to end for one notice type
2. Add the remaining notice types and the Zhejiang API source
3. Add fixture-based tests for parsing and scoring
4. Wire Feishu sync to the real database and document credentials
5. Only then claim the features in `SKILL.md`

<a id="faq"></a>
## FAQ

**Can I use this to monitor procurement today?**
No. There is no working crawler in this repository yet.

**Are the notices or scores fabricated?**
Nothing was fabricated at runtime — there is simply no runtime. The tables above are a design specification.

**Why keep the repository public?**
As a design note and a starting point; the status badges and this README state the limitation up front.

**Is scraping ccgp.gov.cn allowed?**
Any future implementation must respect the site's terms, `robots.txt`, and conservative rate limits, and must not bypass access controls.

<a id="license"></a>
## License

[MIT](LICENSE).