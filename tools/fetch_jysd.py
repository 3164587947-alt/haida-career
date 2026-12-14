#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""采集广东海洋大学就业网（gdou.jysd.com）的宣讲会 / 招聘会 / 招聘公告。

数据来源是学校就业网的公开列表页，仅抓取标题、时间、地点、链接，
不转载公告正文（与原站免责声明口径一致）。

列表页的数据不在 HTML 里，而是被 base64 + deflate 压缩后塞进
<script> 的 unzip("...") 里，需要两层解码：
  1. base64 解码 -> zlib 解压 -> 得到 "view1d" + 空格 + 第二段 base64
  2. 取第二段 base64 解码 -> HTML 片段（前面 94 字符是填充前缀）

用法：
    python tools/fetch_jysd.py              # 抓宣讲会 + 招聘会 + 公告
    python tools/fetch_jysd.py teachin      # 只抓宣讲会
"""

import base64
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
import zlib
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
SITE = "https://gdou.jysd.com"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# 各栏目：路径、每页条数、默认抓几页
KINDS = {
    "teachin": {"path": "/teachin", "kind": "宣讲会", "pages": 3},
    "jobfair": {"path": "/jobfair", "kind": "招聘会", "pages": 2},
    "campus":  {"path": "/campus",  "kind": "招聘公告", "pages": 2},
}


def fetch(url, retry=2):
    """带 UA 和重试的 GET，返回文本。"""
    for attempt in range(retry + 1):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "zh-CN,zh;q=0.9",
            })
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt == retry:
                print("  ! 抓取失败 %s (%s)" % (url, e), file=sys.stderr)
                return ""
            time.sleep(1.5 * (attempt + 1))
    return ""


def decode_list(html):
    """把列表页里 unzip() 压缩的 HTML 片段解出来。没有则返回空串。"""
    m = re.search(r'unzip\("([A-Za-z0-9+/=]+)"\)', html)
    if not m:
        return ""
    blob = m.group(1)
    try:
        stage1 = zlib.decompress(base64.b64decode(blob), 15).decode("utf-8", "replace")
    except (zlib.error, ValueError):
        return ""
    # stage1 形如 "view1d<空格><真正的 base64>"
    parts = stage1.split()
    if not parts:
        return ""
    piece = parts[-1]
    try:
        stage2 = base64.b64decode(piece).decode("utf-8", "replace")
    except (ValueError, UnicodeDecodeError):
        return ""
    # 前面固定有 94 字符的填充前缀
    return stage2[94:] if len(stage2) > 94 else stage2


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return (s.replace("&nbsp;", " ").replace("&amp;", "&")
             .replace("&lt;", "<").replace("&gt;", ">").replace('"', '"').strip())


def parse_teachin(frag):
    """宣讲会：每场是一个 <ul class="infoList teachinList"> 块。"""
    out = []
    for block in re.findall(r'<ul class="infoList teachinList">(.*?)</ul>', frag, re.S):
        a = re.search(r'<a href="(/teachin/view/id/(\d+))" title="([^"]*)"', block)
        if not a:
            continue
        href, tid, title = a.group(1), a.group(2), a.group(3)
        status = re.search(r'class="status-text[^"]*">([^<]*)<', block)
        lis = re.findall(r"<li[^>]*>(.*?)</li>", block, re.S)
        place = strip_tags(lis[1]) if len(lis) > 1 else ""
        when = strip_tags(lis[2]) if len(lis) > 2 else ""
        d, t = split_when(when)
        online = "线上" in (strip_tags(status.group(1)) if status else "") or "线上" in place
        out.append({
            "id": "tc" + tid,
            "title": title.strip(),
            "date": d,
            "time": t,
            "place": place,
            "kind": "线上宣讲" if online else "宣讲会",
            "online": online,
            "url": SITE + href,
            "src": "就业网",
        })
    return out


def parse_jobfair(frag):
    """招聘会：每个 <ul class="infoList jobfairList"> 块含 名称/地址/时间。"""
    out = []
    for block in re.findall(r'<ul class="infoList jobfairList">(.*?)</ul>', frag, re.S):
        a = re.search(r'<a href="(/jobfair/view/id/(\d+))"\s+title="([^"]*)"', block)
        if not a:
            continue
        href, jid, title = a.group(1), a.group(2), a.group(3).strip()
        lis = [strip_tags(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", block, re.S)]
        when = next((x for x in lis if re.match(r"\d{4}-\d{2}-\d{2}", x)), "")
        d, t = split_when(when)
        # 地点：排除名称列和日期列后剩下的那个
        cand = [x for x in lis if x and not re.match(r"\d{4}-\d{2}-\d{2}", x)
                and x != title and "现场" not in x and "网络" not in x]
        place = cand[0] if cand else ""
        mode = "网络招聘会" if "网络" in block else "现场招聘会"
        out.append({
            "id": "jf" + jid,
            "title": title,
            "date": d,
            "time": t,
            "place": place,
            "kind": "招聘会",
            "mode": mode,
            "online": mode == "网络招聘会",
            "url": SITE + href,
            "src": "就业网",
        })
    return out


def parse_campus(frag):
    """招聘公告：只有标题 + 发布时间，没有具体活动时间，不进日历。"""
    out = []
    for block in re.findall(r'<ul class="infoList">(.*?)</ul>', frag, re.S):
        a = re.search(r'<a href="(/campus/view/id/(\d+))"[^>]*>(.*?)</a>', block, re.S)
        if not a:
            continue
        href, cid = a.group(1), a.group(2)
        title = strip_tags(a.group(3))
        if not title or len(title) < 4:
            continue
        pub = re.search(r"(\d{4}-\d{2}-\d{2})", block)
        out.append({
            "id": "cp" + cid,
            "title": title,
            "date": "",
            "pubDate": pub.group(1) if pub else "",
            "time": "",
            "place": "",
            "kind": "招聘公告",
            "online": False,
            "url": SITE + href,
            "src": "就业网",
            "company": guess_company(title),
        })
    return out


def split_when(s):
    """'2026-12-14 10:00-12:00（周一）' -> ('2026-12-14', '10:00-12:00')"""
    m = re.search(r"(\d{4}-\d{2}-\d{2})\s*([\d:：\-–~ ]*)", s or "")
    if not m:
        return "", ""
    date = m.group(1)
    t = m.group(2).strip().replace("：", ":").replace(" ", "")
    t = re.sub(r"[（(].*$", "", t)
    return date, t


def guess_company(title):
    """从标题里粗提公司名，用于前端按企业分组。"""
    t = re.sub(r"^\d{4}年|宣讲会|招聘会|专场|公告|简章|通知|已举办", "", title)
    m = re.match(r"([\u4e00-\u9fa5A-Za-z()（）·]{4,30}?(?:公司|集团|银行|研究院|事务所|中心|学校|大学|医院))", t)
    return m.group(1) if m else t[:20]


def infer_fields(e):
    """给事件补 nature / campus / grades 三个前端要用的字段。"""
    name = e.get("company") or e.get("title", "")

    # 校区：地点优先，其次看标题里明确写的校区
    place = e.get("place", "") or ""
    title = e.get("title", "") or ""
    hint = place + " " + title
    if "阳江" in hint:
        e["campus"] = "阳江校区"
    elif "海滨" in hint:
        e["campus"] = "海滨校区"
    elif any(k in place for k in ("湖光", "钟海", "慎思", "博文", "广学", "图海", "海纳")):
        e["campus"] = "湖光校区"
    else:
        e["campus"] = "线上" if e.get("online") else ""

    # 单位性质（只做保守判断，判不出的留空，不猜）
    if re.search(r"(集团|公司|厂|研究院|事务所)", name) and re.search(
            r"(中国|中交|中铁|中建|中核|中广核|国家|国网|南方电网|招商局|华润|中远|中海|中国移动|中国电信|中国联通)", name):
        e["nature"] = "soe"
    elif "银行" in name:
        e["nature"] = "soe"
    else:
        e["nature"] = ""

    e["grades"] = ["2027", "2028"]
    e["target"] = ""
    return e


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    kinds = [only] if only in KINDS else list(KINDS.keys())

    all_events = []
    for k in kinds:
        cfg = KINDS[k]
        parser = {"teachin": parse_teachin, "jobfair": parse_jobfair, "campus": parse_campus}[k]
        print("[%s] %s" % (k, cfg["kind"]))
        got = 0
        for page in range(1, cfg["pages"] + 1):
            url = SITE + cfg["path"] if page == 1 else "%s%s/index/domain/gdou/a/y/page/%d" % (SITE, cfg["path"], page)
            html = fetch(url)
            if not html:
                break
            frag = decode_list(html)
            if not frag:
                print("  ! 第 %d 页没解出数据" % page, file=sys.stderr)
                break
            items = parser(frag)
            print("  第 %d 页 %d 条" % (page, len(items)))
            all_events.extend(items)
            got += len(items)
            time.sleep(0.8)
        print("  小计 %d 条" % got)

    # 去重（同一 id 只留一条）+ 补字段
    seen, events = set(), []
    for e in all_events:
        if e["id"] in seen:
            continue
        seen.add(e["id"])
        events.append(infer_fields(e))

    # 有日期的按日期升序排在前面，公告类按发布时间倒序排在后面
    # 只保留最近 60 天到未来的场次，避免把 2024 年的旧场次也带进日历
    cutoff = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    dated = sorted([e for e in events if e["date"] and e["date"] >= cutoff],
                   key=lambda x: (x["date"], x["time"]))
    dropped = len([e for e in events if e["date"] and e["date"] < cutoff])
    undated = sorted([e for e in events if not e["date"]],
                     key=lambda x: x.get("pubDate", ""), reverse=True)
    if dropped:
        print("\n  跳过 %d 场 60 天前的旧场次" % dropped)

    out = {
        "channel": "event",
        "label": "宣讲与招聘活动",
        "updated": datetime.now().strftime("%Y-%m-%d"),
        "source": "广东海洋大学就业网 gdou.jysd.com",
        "items": dated + undated,
    }
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, "events.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    today = datetime.now().strftime("%Y-%m-%d")
    upcoming = [e for e in dated if e["date"] >= today]
    print("\n写入 %s" % p)
    print("写入 %d 条（有日期 %d / 公告 %d），其中未来 %d 场"
          % (len(dated) + len(undated), len(dated), len(undated), len(upcoming)))


if __name__ == "__main__":
    main()
