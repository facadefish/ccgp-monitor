#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sync SQLite data to Feishu (Lark) Bitable — template version.
Requires lark-cli installed and configured: https://github.com/larksuite/lark-cli

Setup:
  1. Install lark-cli and run `lark-cli auth login`
  2. Set environment variables: FEISHU_BASE_TOKEN, FEISHU_TABLE_ID
  3. Or edit the values below
"""

import sqlite3
import json
import subprocess
import time
import logging
import os
from typing import Dict, Set, List, Any

import config

DB_PATH = config.DB_PATH
BASE_TOKEN = os.environ.get("FEISHU_BASE_TOKEN", "YOUR_BASE_TOKEN_HERE")
TABLE_ID = os.environ.get("FEISHU_TABLE_ID", "YOUR_TABLE_ID_HERE")

# Field mapping: SQLite column → Feishu column name
FIELD_MAP = {
    "source_id": "公告编号",
    "title": "项目标题",
    "notice_type": "公告类型",
    "url": "链接",
    "publish_time": "发布时间",
    "region": "地域",
    "purchaser": "采购人",
    "project_code": "项目编号",
    "budget": "预算金额(万元)",
    "max_price": "最高限价(万元)",
    "agency": "代理机构",
    "bid_deadline": "投标截止时间",
    "open_bid_time": "开标时间",
    "description": "采购需求",
    "matched_keywords": "命中关键词",
    "relevance_score": "商机评分",
    "source": "来源",
}

NOTICE_TYPE_MAP = {
    "gkzb": "招标公告", "zbgg": "中标公告", "cjgg": "成交公告",
    "df_gkzb": "招标公告", "df_zbgg": "中标公告", "df_cjgg": "成交公告",
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def get_all_records_from_db() -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects ORDER BY created_at DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_existing_records_from_feishu() -> Dict[str, str]:
    existing = {}
    offset = 0
    while True:
        cmd = [
            "lark-cli", "base", "+record-list",
            "--base-token", BASE_TOKEN, "--table-id", TABLE_ID,
            "--limit", "200", "--offset", str(offset),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            break
        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            break
        inner = data.get("data", {})
        fields_list = inner.get("fields", [])
        records_data = inner.get("data", [])
        record_ids = inner.get("record_id_list", [])
        if not records_data:
            break
        try:
            sid_index = fields_list.index("公告编号")
        except ValueError:
            break
        for i, vals in enumerate(records_data):
            if sid_index < len(vals) and vals[sid_index]:
                sid = str(vals[sid_index])
                rid = record_ids[i] if i < len(record_ids) else None
                if rid:
                    existing[sid] = rid
        offset += 200
        if offset >= 2000:
            break
        time.sleep(0.5)
    return existing


def build_feishu_record(project: Dict[str, Any]) -> Dict[str, Any]:
    fields = {}
    for db_field, feishu_field in FIELD_MAP.items():
        value = project.get(db_field)
        if value is None or value == "":
            continue
        if db_field == "notice_type":
            fields[feishu_field] = NOTICE_TYPE_MAP.get(value, value)
            continue
        if db_field in ("budget", "max_price", "relevance_score"):
            try:
                fields[feishu_field] = float(value) if value else None
            except (ValueError, TypeError):
                pass
            continue
        fields[feishu_field] = str(value)[:5000]
    if "采购需求" in fields:
        fields["采购需求"] = fields["采购需求"][:2000]
    return fields


def write_record(fields: Dict[str, Any], record_id: str = None) -> bool:
    fields_json = json.dumps(fields, ensure_ascii=False)
    cmd = ["lark-cli", "base", "+record-upsert",
           "--base-token", BASE_TOKEN, "--table-id", TABLE_ID,
           "--json", fields_json]
    if record_id:
        cmd.extend(["--record-id", record_id])
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0


def main():
    logger.info("=== Sync SQLite → Feishu Bitable ===")
    projects = get_all_records_from_db()
    logger.info(f"SQLite records: {len(projects)}")
    if not projects:
        logger.warning("No records, skipping")
        return
    existing = get_existing_records_from_feishu()
    logger.info(f"Feishu existing records: {len(existing)}")
    new, updated, failed = 0, 0, 0
    for p in projects:
        sid = p.get("source_id")
        if not sid:
            continue
        fields = build_feishu_record(p)
        rid = existing.get(sid)
        if write_record(fields, rid):
            if rid:
                updated += 1
            else:
                new += 1
        else:
            failed += 1
        time.sleep(0.3)
    logger.info(f"Done: new={new}, updated={updated}, failed={failed}")


if __name__ == "__main__":
    main()
