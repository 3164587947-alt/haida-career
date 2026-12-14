#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
events.csv → events.json

运营团队每天只需维护 data/events.csv（Excel / 飞书表格导出都行），
运行本脚本自动生成前端读取的 data/events.json。

用法：
    python tools/csv_to_events.py

CSV 字段：
    date       2026-12-09          必填
    time       09:00-11:30         可空
    title      企业名 宣讲会         必填
    place      钟海楼 02017         可空
    campus     湖光校区             可空
    kind       宣讲会/招聘会/专场     可空，默认"宣讲会"
    target     2027届 · 应用化学     可空
    industry   新材料               可空
    channel    job/intern/exam     可空，默认 job
    majorGroup finance/marine/tech/elec/general   可空，默认 general
    nature     soe/foreign/private/public         可空，默认 private
    grades     2027 或 2027|2028    可空，默认当年应届
    url        官方链接              必填
"""
import csv
import json
import os
import sys
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE, "data", "events.csv")
JSON_PATH = os.path.join(BASE, "data", "events.json")

VALID = {
    "channel": {"job", "intern", "exam"},
    "majorGroup": {"finance", "marine", "tech", "elec", "general"},
    "nature": {"soe", "foreign", "private", "public"},
}


def clean(v):
    return (v or "").strip()


def pick(v, field, default):
    v = clean(v)
    if not v:
        return default
    if field in VALID and v not in VALID[field]:
        print(f"  ! 未知 {field}={v}，已回退为 {default}", file=sys.stderr)
        return default
    return v


def main():
    if not os.path.exists(CSV_PATH):
        print("找不到 data/events.csv", file=sys.stderr)
        return 1

    items, skipped = [], 0
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            d = clean(row.get("date"))
            title = clean(row.get("title"))
            if not d or not title:
                skipped += 1
                continue
            try:
                date.fromisoformat(d)
            except ValueError:
                print(f"  ! 第 {n} 行 date 格式错误：{d}", file=sys.stderr)
                skipped += 1
                continue

            grades_raw = clean(row.get("grades"))
            grades = [g.strip() for g in grades_raw.replace("|", ",").split(",") if g.strip()] if grades_raw else [d[:4]]

            items.append({
                "id": "ev-" + d.replace("-", "") + "-" + str(abs(hash(title)) % 10000),
                "title": title,
                "date": d,
                "time": clean(row.get("time")),
                "place": clean(row.get("place")),
                "campus": clean(row.get("campus")),
                "kind": clean(row.get("kind")) or "宣讲会",
                "target": clean(row.get("target")),
                "industry": clean(row.get("industry")),
                "channel": pick(row.get("channel"), "channel", "job"),
                "majorGroup": pick(row.get("majorGroup"), "majorGroup", "general"),
                "nature": pick(row.get("nature"), "nature", "private"),
                "grades": grades,
                "url": clean(row.get("url")) or "https://gdou.jysd.com",
            })

    items.sort(key=lambda x: (x["date"], x["time"]))
    payload = {
        "cat": "events",
        "label": "本校招聘会",
        "desc": "广东海洋大学宣讲会与招聘会日程。数据来源：广东海洋大学就业信息网（gdou.jysd.com）。",
        "source": "https://gdou.jysd.com",
        "updated": date.today().isoformat(),
        "items": items,
        "notice": "由 data/events.csv 自动生成，请勿直接编辑本文件。",
    }
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    print(f"✓ 已生成 data/events.json：{len(items)} 场（跳过 {skipped} 行）")
    today = date.today().isoformat()
    past = [i for i in items if i["date"] < today]
    if past:
        print(f"  提示：其中 {len(past)} 场已过期，前端会自动置灰。建议清掉旧数据。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
