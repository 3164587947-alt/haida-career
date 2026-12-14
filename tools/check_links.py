# -*- coding: utf-8 -*-
"""可重复运行的链接体检脚本"""
import json, ssl, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from collections import Counter

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE

urls = {}
for f in ["jobs", "interns", "exams"]:
    for it in json.load(open(f"data/{f}.json", encoding="utf-8"))["items"]:
        u = (it.get("url") or "").strip()
        urls.setdefault(u, []).append(it["company"])

print("唯一外链:", len(urls))

def check(item):
    u, names = item
    if not u.startswith("http"):
        return u, "无链接", names
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=15, context=ctx)
        return u, r.status, names
    except urllib.error.HTTPError as e:
        return u, e.code, names
    except Exception as e:
        return u, type(e).__name__, names

res = []
with ThreadPoolExecutor(max_workers=24) as ex:
    for i, r in enumerate(ex.map(check, urls.items()), 1):
        res.append(r)
        if i % 60 == 0: print(f"  {i}/{len(urls)}", flush=True)

ok = [r for r in res if isinstance(r[1], int) and 200 <= r[1] < 400]
blocked = [r for r in res if r[1] in (403, 405, 412, 421, 429, 458, 567)]
server_err = [r for r in res if isinstance(r[1], int) and r[1] >= 500 or r[1] in (404, 410)]
net_err = [r for r in res if isinstance(r[1], str) and r[1] not in ("无链接",)]
empty = [r for r in res if r[1] == "无链接"]

print(f"\n正常 {len(ok)} | 反爬 {len(blocked)} | 失效/错误 {len(server_err)} | 连接失败 {len(net_err)} | 无链接 {len(empty)}")

if server_err:
    print("\n=== 需处理：4xx/5xx ===")
    for u, c, n in server_err:
        print(f"  [{c}] {u}  <- {'、'.join(n[:2])}")

if net_err:
    print("\n=== 连接失败（可能本地网络限制，需人工抽查）===")
    for u, c, n in net_err:
        print(f"  [{c}] {u}  <- {'、'.join(n[:2])}")

if empty:
    print("\n=== 无链接（页面显示「官网待补」）===")
    for u, c, n in empty:
        print(f"  {'、'.join(n[:3])}")

sys.exit(0 if not server_err else 1)
