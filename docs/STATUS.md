# Repository status audit

_Last checked: 2026-12-23, against branch `feat/six-dimension-scorer`._

This repository is an early skeleton. The README, `SKILL.md` and this note describe an intended capability; they are not a claim that the whole pipeline works.

## Evidence

```bash
wc -c scripts/ccgp_monitor/*.py
#   6521 config.py
#   8795 filter.py
#   5282 sync_to_feishu.py
#    156 export_dataset.py
#    156 main.py
#    156 parser.py
#    156 reporter.py
#    156 scraper.py
#    156 storage.py
#    156 zj_crawler.py

git hash-object scripts/ccgp_monitor/filter.py
# f81a7a18dabfc0cf3c61d5015b71dcf1b4958c6e

git hash-object scripts/ccgp_monitor/main.py \
  scripts/ccgp_monitor/scraper.py scripts/ccgp_monitor/parser.py \
  scripts/ccgp_monitor/storage.py scripts/ccgp_monitor/reporter.py \
  scripts/ccgp_monitor/export_dataset.py scripts/ccgp_monitor/zj_crawler.py
# 984d2de01e7f886abbab4a6efbe89b27e72ae398  (all seven share one blob)

wc -c tests/*.py
#   1609 tests/test_config.py
#   5084 tests/test_filter.py
```

The shared 156-byte blob contains no Python logic; it is placeholder text. `filter.py` is a real implementation (see below).

## What runs

- `filter.py` — the six-dimension scoring stage: `score_project(project, scoring=None, now=None)` returns `relevance_score`, `opportunity_level`, a six-part `breakdown`, `matched_keywords` and `reasons`. Pure functions; no network, no database.
- `tests/test_filter.py` (14 tests) and `tests/test_config.py` (4 tests) — offline unit tests, 18 in total:
  ```bash
  uv run --with pytest --with pyyaml pytest -q tests
  # 18 passed
  ```
- `config.py` loads `profile.yaml`, defines notice-type URLs and request intervals, and prepares data/output directories.
- `scripts/setup.sh` creates a virtual environment (`.venv`) and installs `requirements.txt` (`--dev` also installs `requirements-dev.txt`).
- `.github/workflows/tests.yml` runs the 18-test suite on GitHub Actions for pushes and pull requests (Python 3.12).

## What does not happen

`main.py` is still a placeholder and has no crawler behind it, so no notice is fetched, parsed, stored, reported, exported or synced. `scraper.py`, `parser.py`, `storage.py`, `reporter.py`, `export_dataset.py` and `zj_crawler.py` are still 156-byte placeholder files. `sync_to_feishu.py` is a template that needs `lark-cli`, `FEISHU_BASE_TOKEN`, `FEISHU_TABLE_ID` and a populated SQLite database.

The scorer has no CLI: call `filter.score_project()` from Python.

## Plan to make the status obsolete

1. Implement and test one notice type end to end (`gkzb`): fetch → parse → score → store → report. (The score stage exists; fetching, parsing, storing and reporting do not.)
2. Add the remaining national and regional types, then the Zhejiang source.
3. Add fixture tests for the parser so regressions are visible (scorer tests already exist in `tests/test_filter.py`).
4. Connect Feishu sync to the real database and document the setup.
5. Update README, `SKILL.md` and the status badges only after the whole pipeline runs.

Until then, keep the "early skeleton" badges and the warning in the README.
