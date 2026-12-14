#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探测企业官方招聘入口，提升「直达招聘页」的比例。

现状：大部分条目指向企业官网首页，学生点进去还要自己找「人才招聘」。
思路：对每个已有官网域名，尝试常见的招聘子域与路径，
      命中「标题/正文含招聘类关键词」的地址才认，宁缺毋滥。

输出：tools/job_links.py（id -> url 映射），由 build_data.py 读取覆盖。

用法：
    python tools/probe_joblinks.py --limit 20      # 抽查 20 家，看命中率
    python tools/probe_joblinks.py                 # 全量
    python tools/probe_joblinks.py --apply         # 把结果写入 job_links.py
"""

import argparse
import json
import os
import re
import socket
import ssl
import sys
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

_DNS_CACHE = {}

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "tools", "job_links.py")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# 招聘页特征词：标题或正文命中即认为这是招聘入口
HIT = re.compile(r"(人才招聘|招聘信息|校园招聘|社会招聘|加入我们|招贤纳士|"
                 r"职位搜索|招聘职位|校园招募|人才引进|岗位招聘|招聘官网)")

SUB = ["zhaopin", "campus", "job", "jobs", "hr", "career", "careers",
       "recruit", "join", "talent", "zp"]
PATH = ["/zhaopin", "/campus", "/career", "/jobs", "/hr", "/join",
        "/talent", "/recruit", "/rczp", "/job"]

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def get(url, timeout=6):
    """取页面，返回 (状态码, 文本前 N 字节)。失败返回 (0, '')。"""
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            if r.status != 200:
                return r.status, ""
            raw = r.read(60000)
            ct = r.headers.get("Content-Type", "")
            if "html" not in ct.lower() and "text" not in ct.lower():
                return 0, ""
            return 200, raw.decode("utf-8", "replace")
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError,
            OSError, ssl.SSLError, ValueError):
        return 0, ""


def looks_like_job(html):
    """判断页面是不是招聘页：标题命中，或正文密集出现招聘词。"""
    if not html:
        return False
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    title = m.group(1) if m else ""
    if HIT.search(title):
        return True
    # 正文命中 2 处以上才算，避免页脚一个「人才招聘」链接误判
    return len(HIT.findall(html)) >= 2


def candidates(url):
    """由官网首页推导可能存在的招聘地址。"""
    try:
        p = urlparse(url)
    except ValueError:
        return []
    host = p.netloc.lower()
    if not host:
        return []
    root = re.sub(r"^www\.", "", host)
    out = []
    for s in SUB:
        # 子域先做 DNS 预检，解析不了就不必发 HTTP 请求，省掉大量超时
        cand_host = "%s.%s" % (s, root)
        if resolves(cand_host):
            out.append("https://%s/" % cand_host)
    for path in PATH:
        out.append("https://%s%s" % (host, path))
    return out


def resolves(host, timeout=2.0):
    """域名能否解析。缓存结果，避免重复查询。"""
    if host in _DNS_CACHE:
        return _DNS_CACHE[host]
    old = socket.getdefaulttimeout()
    socket.setdefaulttimeout(timeout)
    try:
        socket.gethostbyname(host)
        ok = True
    except (socket.error, UnicodeError):
        ok = False
    finally:
        socket.setdefaulttimeout(old)
    _DNS_CACHE[host] = ok
    return ok


def probe_one(item):
    """对单个企业探测，返回命中项列表 [(url, title)]。"""
    url = item.get("url") or ""
    if not url.startswith("http"):
        return item, []
    hits = []
    for c in candidates(url):
        status, html = get(c)
        if status != 200 or not looks_like_job(html):
            continue
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        hits.append((c, (m.group(1).strip() if m else "")[:40]))
        if len(hits) >= 2:
            break
    return item, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="只测前 N 家，用于评估命中率")
    ap.add_argument("--apply", action="store_true", help="写入 tools/job_links.py")
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    items = []
    for f in ("jobs.json", "interns.json"):
        p = os.path.join(DATA, f)
        if os.path.exists(p):
            items.extend(json.load(open(p, encoding="utf-8"))["items"])

    # 已经有招聘页的和没有官网的都不用再探
    todo = [i for i in items if i.get("url", "").startswith("http") and not i.get("jobLink")]
    if args.limit:
        todo = todo[:args.limit]
    print("待探测 %d 家（已有招聘页 %d 家跳过）"
          % (len(todo), sum(1 for i in items if i.get("jobLink"))))

    results, done = {}, 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(probe_one, it): it for it in todo}
        for fu in as_completed(futs):
            item, hits = fu.result()
            done += 1
            if hits:
                results[item["id"]] = {"company": item["company"], "hits": hits}
                print("  ✓ %-22s %s" % (item["company"][:22], hits[0][0]))
            if done % 25 == 0:
                print("  ... %d/%d，已命中 %d" % (done, len(todo), len(results)),
                      file=sys.stderr)

    rate = 100.0 * len(results) / max(len(todo), 1)
    print("\n命中 %d / %d（%.1f%%）" % (len(results), len(todo), rate))

    if not args.apply:
        print("（预览模式，未写入。确认后可加 --apply）")
        return

    lines = ['# -*- coding: utf-8 -*-',
             '"""由 tools/probe_joblinks.py 自动生成，勿手改。',
             '',
             'id -> 已探测确认的官方招聘入口。build_data.py 会用它覆盖 url，',
             '并把 jobLink 标记为 True。"""',
             '',
             'LINKS = {']
    for iid, v in sorted(results.items()):
        lines.append('    %-24r: %r,  # %s' % (iid, v["hits"][0][0], v["company"][:20]))
    lines.append("}")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("已写入 %s（%d 条）" % (OUT, len(results)))


if __name__ == "__main__":
    main()
