#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把佛山/东莞/珠海三城数据并入 data_leaders.py（保留原有条目）"""

import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools"))


def norm(name):
    s = re.sub(r"[\s（）()·\-—]", "", str(name))
    for suf in ["股份有限公司", "有限责任公司", "有限公司", "集团公司", "集团", "控股", "公司"]:
        s = s.replace(suf, "")
    return s


def majors_of(note):
    m = re.search(r"(?:对口|对应|面向)(?:专业)?[：:]?(.+?)(?:[。；;]|$)", note)
    if m:
        s = m.group(1).strip("（）() 、，,")
        if s and len(s) <= 60:
            return "/".join(x.strip() for x in re.split(r"[、,，/]", s) if x.strip())[:120]
    return "不限专业"


def main():
    import data_leaders
    old = list(data_leaders.ROWS)
    seen = {norm(r[1]) for r in old}

    added = []
    for f in ["_c_fs.json", "_c_dg.json", "_c_zh.json"]:
        p = os.path.join(BASE, "tools", f)
        if not os.path.exists(p):
            print(f"跳过 {f}")
            continue
        data = json.load(open(p, encoding="utf-8"))
        n = 0
        for it in data["items"]:
            k = norm(it["company"])
            if k in seen:
                print(f"  重复跳过: {it['company']}")
                continue
            seen.add(k)
            added.append(it)
            n += 1
        print(f"{f}: 新增 {n}")

    lines = ['# -*- coding: utf-8 -*-',
             '"""行业龙头补充数据（子代理研究 + 交叉去重生成）"""',
             '',
             'ROWS = [']

    idx = 0
    for r in old:
        idx += 1
        lines.append("    (" + ", ".join(_q(x) for x in r) + "),")

    for it in added:
        idx += 1
        row = (
            "lr%03d" % idx,
            it["company"],
            it["sub"],
            it["region"],
            it.get("hq") or "全国",
            "2027,2028",
            majors_of(it["note"]),
            "秋招 9-11 月",
            it["url"],
            it["note"],
            ",".join(it.get("tags", [])[:3]),
            it["nature"],
        )
        lines.append("    (" + ", ".join(_q(x) for x in row) + "),")

    lines.append("]")
    open(os.path.join(BASE, "tools", "data_leaders.py"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"\n合计 {idx} 条（原有 {len(old)} + 新增 {len(added)}）")


def _q(s):
    return '"' + str(s).replace('"', "'") + '"'


if __name__ == "__main__":
    main()
