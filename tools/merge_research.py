#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 workflow 研究结果转成站点数据源，并与现有数据去重"""

import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
SPILL = sys.argv[1] if len(sys.argv) > 1 else None


def norm(name):
    """公司名归一化，用于去重"""
    s = str(name)
    s = re.sub(r"[\s（）()·\-—]", "", s)
    for suf in ["股份有限公司", "有限责任公司", "有限公司", "集团公司", "集团", "控股", "公司"]:
        s = s.replace(suf, "")
    return s


def parse_items(raw):
    """容错解析：逐个对象提取，跳过被截断的部分"""
    objs = re.findall(r'\{\s*"company":\s*".*?"tags":\s*\[[^\]]*\]\s*\}', raw, re.S)
    items, bad = [], 0
    for o in objs:
        try:
            items.append(json.loads(o, strict=False))
        except Exception:
            bad += 1
    if bad:
        print(f"  (跳过 {bad} 个无法解析的残缺对象)")
    return items


def main():
    items = []
    for path in sys.argv[1:]:
        raw = open(path, encoding="utf-8").read()
        got = parse_items(raw)
        print(f"{os.path.basename(path)}: {len(got)} 家")
        items.extend(got)
    print(f"研究结果合计 {len(items)} 家")

    # 现有基础数据里的公司名（不读 leaders，避免自己和自己去重）
    sys.path.insert(0, os.path.join(BASE, "tools"))
    import data_soe1, data_soe2, data_fin, data_marine, data_tech
    existing = set()
    for mod in (data_soe1, data_soe2, data_fin, data_marine, data_tech):
        for r in mod.ROWS:
            existing.add(norm(r[1]))
    # 已收录的 leaders
    old = []
    try:
        import data_leaders
        old = list(data_leaders.ROWS)
        for r in old:
            existing.add(norm(r[1]))
    except Exception:
        pass
    print(f"基础数据公司 {len(existing) - len(old)} 家，已收录补充 {len(old)} 家")

    seen = set()
    new = []
    dup = []
    for it in items:
        k = norm(it["company"])
        if k in existing or k in seen:
            dup.append(it["company"])
            continue
        seen.add(k)
        new.append(it)

    print(f"新增 {len(new)} 家，与现有重复 {len(dup)} 家")

    # 生成 python 数据行
    def majors_of(note):
        m = re.search(r"(?:对口|对应|面向)(.+?)(?:[。；;]|$)", note)
        if m:
            s = m.group(1).strip("（）() 、，,")
            s = re.sub(r"^(专业)?[:：]?", "", s)
            if s and len(s) <= 60:
                return "/".join(x.strip() for x in re.split(r"[、,，/]", s) if x.strip())[:120]
        return "不限专业"

    lines = []
    lines.append("# -*- coding: utf-8 -*-")
    lines.append('"""行业龙头补充数据（多路子代理研究 + 交叉去重生成）"""')
    lines.append("")
    lines.append("ROWS = [")
    for idx, it in enumerate(new):
        cid = "lr%03d" % (idx + 1)
        company = it["company"].replace('"', "'")
        sub = it["sub"].replace('"', "'")
        note = it["note"].replace('"', "'")
        tags = ",".join(it.get("tags", [])[:3]).replace('"', "'")
        hq = it.get("hq", "").replace('"', "'")
        city = hq if hq else "全国"
        majors = majors_of(it["note"]).replace('"', "'")
        lines.append(
            f'    ("{cid}", "{company}", "{sub}", "{it["region"]}", "{city}", "2027,2028",\n'
            f'     "{majors}", "秋招 9-11 月",\n'
            f'     "{it["url"]}", "{note}", "{tags}", "{it["nature"]}"),'
        )
    # 保留原有的 leaders
    import data_leaders as _dl
    src = open(os.path.join(BASE, "tools", "data_leaders.py"), encoding="utf-8").read()
    body = src[src.index("ROWS = ["):]
    lines_src = body.split("\n")[1:-2]
    for line in lines_src:
        lines.append(line)
    lines.append("]")

    out = os.path.join(BASE, "tools", "data_leaders.py")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"已写入 {out}")

    # 重复清单输出
    if dup:
        print("\n以下条目已存在，跳过：")
        for d in dup[:40]:
            print("  -", d)


if __name__ == "__main__":
    main()
