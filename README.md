<h1 align="center">CCGP Monitor</h1>

<p align="center"><strong>A design-stage monitor for China's government procurement notices (ccgp.gov.cn), for procurement analysts and AI agents.</strong><br/>
Keyword filtering and a six-dimension opportunity score — scoring implemented and unit-tested, crawling not implemented.<br/>
Run the test suite: <code>bash scripts/setup.sh --dev</code> then <code>python -m pytest -q tests</code>.</p>

<p align="center"><a href="README.zh-CN.md">简体中文</a> · <strong>English</strong></p>

<p align="center">
  <img alt="Status: early skeleton" src="https://img.shields.io/badge/status-early%20skeleton-c2410c?style=flat-square">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2f6f4e?style=flat-square"></a>
  <img alt="Scoring: implemented" src="https://img.shields.io/badge/scoring-implemented-2f6f4e?style=flat-square">
  <img alt="Tests: 18 passing" src="https://img.shields.io/badge/tests-18%20passing-2f6f4e?style=flat-square">
  <img alt="Crawler: not implemented" src="https://img.shields.io/badge/crawler-not%20implemented-b91c1c?style=flat-square">
</p>

<p align="center"><img src="docs/status.svg" alt="CCGP Monitor module status: filter.py scoring is implemented; fetch, parse, store and report are placeholders" width="760"></p>

> [!IMPORTANT]
> **This repository is an early skeleton, not a working crawler.**
> Seven of the ten modules under `scripts/ccgp_monitor/` are placeholder files, and no notice has ever been fetched by this code. The six-dimension scoring stage in `filter.py` is implemented and covered by offline tests; the fetch → parse → store → report path is not.
> See [docs/STATUS.md](docs/STATUS.md) for the file-by-file audit.

## Contents

| Understand it | Run it | Details |
| --- | --- | --- |
| [What exists today](#exists) | [Setup](#setup) | [Module status](#modules) |
| [Scoring model](#design) | [Configuration](#config) | [Roadmap](#roadmap) |
| [Tests](#tests) | [FAQ](#faq) | [License](#license) |

<a id="exists"></a>
## What exists today

| Piece | State |
| --- | --- |
| `profile.yaml` configuration schema (keywords, tiers, budget ranges) | Present, with a water-sector example under `profiles/` |
| `config.py` — loads `profile.yaml`, defines notice-type URLs and request intervals | Working |
| `filter.py` — six-dimension opportunity scorer (pure functions) | **Implemented**, with offline tests |
| `tests/` — 18 pytest tests for the scorer and the config loader | **Working** |
| `scripts/setup.sh` — creates a venv and installs the requirements | Working |
| `sync_to_feishu.py` — Feishu Bitable sync template (requires `lark-cli` + tokens) | Template; depends on a database that the crawler never creates yet |
| `main.py`, `scraper.py`, `parser.py`, `storage.py`, `reporter.py`, `export_dataset.py`, `zj_crawler.py` | **Placeholders** — 156-byte stub files, no logic |
| `SKILL.md` agent definition | Describes the intended capability; treat it as a design brief, not a status report |

There is no CLI yet: `main.py` is a placeholder. The scoring functions in `filter.py` can be called directly (see [Scoring model](#design) and [Tests](#tests)).

<a id="design"></a>
## Scoring model

`scripts/ccgp_monitor/filter.py` implements the six-dimension, 100-point model from `SKILL.md`:

| Dimension | Max | Rule |
| --- | --- | --- |
| Keyword match | 25 | Main keyword 15 each, broad keyword 8 each; broad capped at 16, dimension capped at 25; text matched by a main keyword is masked before broad matching |
| Budget range | 20 | optimal 50–500 万元 = 20, good 500–2000 = 15, large 2000–5000 = 10; bands are checked in that order |
| Region priority | 20 | tier1 = 20, tier2 = 15, tier3 = 12 (tiers from `profile.yaml`) |
| Time urgency | 15 | deadline ≤7 days = 15, ≤14 days = 12, expired = 0 |
| Purchaser quality | 10 | industry keyword = 10, government keyword = 7 |
| Competition | 10 | neutral 5 for now (no dynamic model yet) |

Action levels: ≥70 `high`, ≥50 `follow_up`, ≥30 `watch`, below 30 `skip`. With the neutral competition default the highest score a project can receive is 95 of 100.

```python
import sys
from datetime import datetime

sys.path.insert(0, "scripts")
from ccgp_monitor import filter as scoring

scoring.score_project({
    "title": "某市智慧水务平台建设项目", "budget": 280, "region": "浙江",
    "bid_deadline": "2026-04-08 12:00:00", "purchaser": "某市水务局",
}, now=datetime(2026, 4, 1, 12))
```

The crawler, parser and storage layers are still placeholders: the scorer only scores the fields you pass to it.

<a id="setup"></a>
## Setup

```bash
git clone https://github.com/facadefish/ccgp-monitor.git
cd ccgp-monitor
bash scripts/setup.sh
```

The setup script creates a virtual environment at `.venv` and installs `requirements.txt`; add `--dev` to also install the test dependencies. Because most modules are placeholders, treat this as preparing a development environment rather than installing a tool.

If you want to pick the project up: implement `scraper.py` (HTTP + rate limiting) and `parser.py` (HTML → records), then `storage.py` (SQLite), `reporter.py`, `export_dataset.py` and `main.py` to wire the scoring stage and the rest together. The scorer in `filter.py` is ready to use, and `config.py` already holds its configuration surface.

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
| `scripts/ccgp_monitor/filter.py` | 8,795 | Six-dimension scorer, unit-tested |
| `scripts/ccgp_monitor/sync_to_feishu.py` | 5,282 | Template; needs `lark-cli` and a real database |
| `scripts/setup.sh` | 1,560 | Working environment bootstrap (use `--dev` for test deps) |
| `tests/test_filter.py` | 5,084 | 14 tests for the scorer |
| `tests/test_config.py` | 1,609 | 4 tests for the config loader |
| `main.py`, `scraper.py`, `parser.py`, `storage.py`, `reporter.py`, `export_dataset.py`, `zj_crawler.py` | 156 each | Placeholder text, no implementation |

The seven placeholders share one Git blob; `docs/STATUS.md` records the hash so the claim is reproducible. `filter.py` has its own blob hash there too.

<a id="tests"></a>
## Tests

The suite is offline — no network, no database.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests          # 18 passed
```

With `uv`: `uv run --with pyyaml --with pytest pytest -q tests`. CI runs the same suite on push and pull request (`.github/workflows/tests.yml`).

<a id="roadmap"></a>
## Roadmap

1. Implement the `gkzb` fetch → parse → store → report path end to end (the scoring stage exists)
2. Add the remaining notice types and the Zhejiang API source
3. Add fixture-based tests for the parser (scorer tests already live in `tests/test_filter.py`)
4. Wire Feishu sync to the real database and document credentials
5. Only then claim the full features in `SKILL.md`

<a id="faq"></a>
## FAQ

**Can I use this to monitor procurement today?**
No. There is no working crawler in this repository yet.

**Can I use the scoring function today?**
Yes. `filter.score_project()` is a pure function with offline tests; it scores a dict you supply and does not fetch anything.

**Are the notices or scores fabricated?**
No notice exists: nothing has been fetched. The scorer is real code with real tests. `examples/sample-output.md` is an illustrative mock-up, not a captured run.

**Why keep the repository public?**
As a design note and a starting point; the status badges and this README state the limitation up front.

**Is scraping ccgp.gov.cn allowed?**
Any future implementation must respect the site's terms, `robots.txt`, and conservative rate limits, and must not bypass access controls.

<a id="license"></a>
## License

[MIT](LICENSE).
