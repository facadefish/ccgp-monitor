<h1 align="center">CCGP Monitor</h1>

<p align="center"><strong>面向中国政府采购网（ccgp.gov.cn）公告的设计阶段监控骨架，供采购分析人员和 AI agent 使用。</strong><br/>
关键词过滤 + 六维商机评分 —— 评分已实现并有单元测试，抓取尚未实现。<br/>
跑测试：<code>bash scripts/setup.sh --dev</code>，然后 <code>python -m pytest -q tests</code>。</p>

<p align="center"><a href="README.md">English</a> · <strong>简体中文</strong></p>

<p align="center">
  <img alt="状态：早期骨架" src="https://img.shields.io/badge/status-early%20skeleton-c2410c?style=flat-square">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square">
  <a href="LICENSE"><img alt="许可证：MIT" src="https://img.shields.io/badge/license-MIT-2f6f4e?style=flat-square"></a>
  <img alt="评分：已实现" src="https://img.shields.io/badge/scoring-implemented-2f6f4e?style=flat-square">
  <img alt="测试：18 通过" src="https://img.shields.io/badge/tests-18%20passing-2f6f4e?style=flat-square">
  <img alt="爬虫：未实现" src="https://img.shields.io/badge/crawler-not%20implemented-b91c1c?style=flat-square">
</p>

<p align="center"><img src="docs/status.svg" alt="CCGP Monitor 模块状态：filter.py 评分已实现；抓取、解析、入库与报告仍是占位文件" width="760"></p>

> [!IMPORTANT]
> **本仓库仍是一个早期骨架，不是能用的爬虫。**
> `scripts/ccgp_monitor/` 下十个模块里有七个是占位文件，这份代码从未抓取过任何公告。`filter.py` 的六维评分阶段已经实现，并有离线测试；「抓取 → 解析 → 入库 → 报告」这条链路还没有实现。
> 逐文件审计见 [docs/STATUS.md](docs/STATUS.md)。

## 目录

| 了解它 | 跑起来 | 细节 |
| --- | --- | --- |
| [现状](#exists) | [安装](#setup) | [模块状态](#modules) |
| [评分模型](#design) | [配置](#config) | [路线图](#roadmap) |
| [测试](#tests) | [常见问题](#faq) | [许可证](#license) |

<a id="exists"></a>
## 现状

| 项目 | 状态 |
| --- | --- |
| `profile.yaml` 配置结构（关键词、区域分层、预算区间） | 已有，`profiles/` 下有水务行业示例 |
| `config.py` —— 读取 `profile.yaml`，定义公告类型 URL 与请求间隔 | 可用 |
| `filter.py` —— 六维商机评分器（纯函数） | **已实现**，有离线测试 |
| `tests/` —— 18 个 pytest 测试，覆盖评分器与配置加载 | **可用** |
| `scripts/setup.sh` —— 创建虚拟环境并安装依赖 | 可用 |
| `sync_to_feishu.py` —— 飞书多维表格同步模板（需要 `lark-cli` 与 token） | 模板；依赖爬虫尚不会创建的数据库 |
| `main.py`、`scraper.py`、`parser.py`、`storage.py`、`reporter.py`、`export_dataset.py`、`zj_crawler.py` | **占位文件** —— 156 字节的存根，没有逻辑 |
| `SKILL.md` agent 定义 | 描述的是设计目标，请当设计简报看，不是现状报告 |

目前还没有 CLI：`main.py` 是占位文件。`filter.py` 的评分函数可以直接调用（见[评分模型](#design)与[测试](#tests)）。

<a id="design"></a>
## 评分模型

`scripts/ccgp_monitor/filter.py` 实现了 `SKILL.md` 里的六维、100 分评分模型：

| 维度 | 满分 | 规则 |
| --- | --- | --- |
| 关键词匹配 | 25 | 核心词每个 15 分，泛词每个 8 分；泛词部分封顶 16，该维度封顶 25；已被核心词命中的文字先遮蔽，不再按泛词重复计分 |
| 预算区间 | 20 | optimal 50–500 万元 = 20，good 500–2000 = 15，large 2000–5000 = 10；按此顺序匹配 |
| 区域优先级 | 20 | tier1 = 20，tier2 = 15，tier3 = 12（分层取自 `profile.yaml`） |
| 时间紧迫度 | 15 | 截止 ≤7 天 = 15，≤14 天 = 12，已过期 = 0 |
| 采购人质量 | 10 | 行业关键词 = 10，政府关键词 = 7 |
| 竞争度 | 10 | 目前固定中性 5 分（暂无动态模型） |

行动等级：≥70 `high`，≥50 `follow_up`，≥30 `watch`，低于 30 `skip`。按当前竞争度默认 5 分计，一个项目能拿到的最高分是 95 / 100。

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

爬虫、解析和存储层仍是占位文件：评分器只对你传入的字段打分。

<a id="setup"></a>
## 安装

```bash
git clone https://github.com/facadefish/ccgp-monitor.git
cd ccgp-monitor
bash scripts/setup.sh
```

安装脚本会在 `.venv` 创建虚拟环境并安装 `requirements.txt`；加 `--dev` 会一并安装测试依赖。因为大多数模块还是占位文件，请把这当作准备开发环境，而不是安装一个能用的工具。

想接手这个项目：先实现 `scraper.py`（HTTP + 限速）与 `parser.py`（HTML → 记录），再补 `storage.py`（SQLite）、`reporter.py`、`export_dataset.py`、`main.py`，把评分阶段和其余部分接起来。`filter.py` 的评分器已经可用，`config.py` 也已经准备好配置入口。

<a id="config"></a>
## 配置

仓库根目录的 `profile.yaml` 放关键词与评分权重：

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

`profiles/water-full.yaml` 是一份更完整的水务行业示例。`config.py` 在 `profile.yaml` 存在时读取它，否则退回内置默认值。

<a id="modules"></a>
## 模块状态

| 路径 | 字节 | 状态 |
| --- | --- | --- |
| `scripts/ccgp_monitor/config.py` | 6,521 | 可用的配置加载器 |
| `scripts/ccgp_monitor/filter.py` | 8,795 | 六维评分器，有单元测试 |
| `scripts/ccgp_monitor/sync_to_feishu.py` | 5,282 | 模板；需要 `lark-cli` 和真实数据库 |
| `scripts/setup.sh` | 1,560 | 可用的环境引导脚本（加 `--dev` 可装测试依赖） |
| `tests/test_filter.py` | 5,084 | 评分器的 14 个测试 |
| `tests/test_config.py` | 1,609 | 配置加载器的 4 个测试 |
| `main.py`、`scraper.py`、`parser.py`、`storage.py`、`reporter.py`、`export_dataset.py`、`zj_crawler.py` | 各 156 | 占位文本，没有实现 |

七个占位文件共用同一个 Git blob；`docs/STATUS.md` 记录了该哈希，可复现这个说法。`filter.py` 的 blob 哈希也在那里。

<a id="tests"></a>
## 测试

测试套件全程离线 —— 不联网、不碰数据库。

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests          # 18 passed
```

用 `uv`：`uv run --with pyyaml --with pytest pytest -q tests`。CI 会在 push 和 pull request 上跑同一套测试（`.github/workflows/tests.yml`）。

<a id="roadmap"></a>
## 路线图

1. 打通 `gkzb` 的「抓取 → 解析 → 入库 → 报告」端到端链路（评分阶段已完成）
2. 补上其余公告类型与浙江数据源
3. 给解析器补 fixture 测试（评分器测试已在 `tests/test_filter.py`）
4. 把飞书同步接到真实数据库并写好凭据说明
5. 到那时才在 `SKILL.md` 里完整宣称这些能力

<a id="faq"></a>
## 常见问题

**现在就能用它监控采购公告吗？**
不能。这个仓库还没有能用的爬虫。

**现在能用它的评分函数吗？**
可以。`filter.score_project()` 是带离线测试的纯函数；它只给你传入的字典打分，不抓取任何数据。

**公告或评分是编造的吗？**
不存在公告：从未抓取过。评分器是真代码、真测试。`examples/sample-output.md` 只是示意性样张，不是真实运行结果。

**为什么把仓库公开？**
当作设计笔记和起点；状态徽章和本 README 已经把限制写在最前面。

**抓取 ccgp.gov.cn 合法吗？**
任何后续实现都必须遵守网站条款、`robots.txt` 与保守的限速，并且不得绕过访问控制。

<a id="license"></a>
## 许可证

[MIT](LICENSE)。
