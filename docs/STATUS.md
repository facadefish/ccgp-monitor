# Repository status audit

_Last checked: 2026-11-30, against `main` at the commit shown in `git log -1`._

This repository is an early skeleton. The README, `SKILL.md` and this note describe an intended capability; they are not a claim that the pipeline works.

## Evidence

```bash
wc -c scripts/ccgp_monitor/*.py
#   6521 config.py
#   5282 sync_to_feishu.py
#    156 export_dataset.py
#    156 filter.py
#    156 main.py
#    156 parser.py
#    156 reporter.py
#    156 scraper.py
#    156 storage.py
#    156 zj_crawler.py

git hash-object scripts/ccgp_monitor/main.py \
  scripts/ccgp_monitor/scraper.py scripts/ccgp_monitor/parser.py \
  scripts/ccgp_monitor/filter.py scripts/ccgp_monitor/storage.py \
  scripts/ccgp_monitor/reporter.py scripts/ccgp_monitor/export_dataset.py \
  scripts/ccgp_monitor/zj_crawler.py
# 984d2de01e7f886abbab4a6efbe89b27e72ae398  (all eight share one blob)
```

The shared 156-byte blob contains no Python logic; it is placeholder text.

## What runs

- `scripts/setup.sh` creates a virtual environment and installs `requests`, `beautifulsoup4`, `lxml` and `pyyaml`.
- `scripts/ccgp_monitor/config.py` loads `profile.yaml`, defines notice-type URLs and request intervals, and prepares data/output directories.

## What does not happen

`main.py` has no crawler behind it, so no notice is fetched, parsed, scored, stored, reported, exported or synced. `sync_to_feishu.py` is a template that needs `lark-cli`, `FEISHU_BASE_TOKEN`, `FEISHU_TABLE_ID` and a populated SQLite database.

## Plan to make the status obsolete

1. Implement and test one notice type end to end (`gkzb`): fetch → parse → score → store → report.
2. Add the remaining national and regional types, then the Zhejiang source.
3. Add fixture tests for parser and scorer so regressions are visible.
4. Connect Feishu sync to the real database and document the setup.
5. Update README, `SKILL.md` and the status badges only after the pipeline runs.

Until then, keep the "early skeleton" badges and the warning in the README.