#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键数据更新流水线

用法：
    python tools/update.py             # 全量（含链接探测，最慢）
    python tools/update.py --fast      # 跳过链接探测，日常用这个
    python tools/update.py --dry-run   # 只打印要跑什么，不执行

每一步失败即停，不会带着半套数据继续往下跑。
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(BASE, "tools")
DATA = os.path.join(BASE, "data")

# (脚本名, 说明, 是否 fast 模式跳过, 超时秒)
STEPS = [
    ("fetch_jysd.py",    "抓取宣讲会与招聘公告", False, 300),
    ("probe_joblinks.py", "探测企业招聘子域名",   True,  900),
    ("build_data.py",    "合并源数据生成 jobs/interns/exams", False, 300),
    ("build_report.py",  "重算数据报告页",        False, 180),
]


def log(msg):
    print(msg, flush=True)


def run_step(script, desc, timeout, dry):
    path = os.path.join(TOOLS, script)
    if not os.path.exists(path):
        log("  [跳过] %s 不存在" % script)
        return True

    log("  → %s（%s）" % (desc, script))
    if dry:
        return True

    t0 = time.time()
    try:
        p = subprocess.run(
            [sys.executable, path],
            cwd=BASE,
            capture_output=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        log("  [失败] 超时（%ds）" % timeout)
        return False
    except Exception as e:
        log("  [失败] %s" % e)
        return False

    cost = time.time() - t0
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()

    if p.returncode != 0:
        log("  [失败] 退出码 %d，用时 %.1fs" % (p.returncode, cost))
        if err:
            log("  错误输出：")
            for line in err.splitlines()[-8:]:
                log("    " + line)
        return False

    log("  [完成] %.1fs" % cost)
    for line in out.splitlines()[-4:]:
        log("    " + line)
    return True


def bump_version(dry):
    """把 7 个页面的 ?v=N 统一加一，并写 data/meta.json"""
    pages = [f for f in os.listdir(BASE) if f.endswith(".html")]
    current = 0
    pat = re.compile(r"\?v=(\d+)")

    for f in pages:
        with open(os.path.join(BASE, f), encoding="utf-8") as fh:
            for m in pat.finditer(fh.read()):
                current = max(current, int(m.group(1)))

    new = current + 1
    log("  → 版本号 %d → %d" % (current, new))
    if dry:
        return new

    touched = 0
    for f in pages:
        p = os.path.join(BASE, f)
        with open(p, encoding="utf-8") as fh:
            s = fh.read()
        s2 = pat.sub("?v=%d" % new, s)
        if s2 != s:
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(s2)
            touched += 1

    counts = {}
    for name, key in (("jobs.json", "jobs"), ("interns.json", "interns"),
                      ("exams.json", "exams"), ("events.json", "events")):
        p = os.path.join(DATA, name)
        try:
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            counts[key] = len(d["items"]) if isinstance(d, dict) and "items" in d else len(d)
        except Exception:
            counts[key] = None

    meta = {
        "version": new,
        "updated": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "counts": counts,
    }
    with open(os.path.join(DATA, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)

    log("  [完成] 改动 %d 个页面，meta.json 已写入" % touched)
    log("    %s" % json.dumps(counts, ensure_ascii=False))
    return new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="跳过链接探测")
    ap.add_argument("--dry-run", action="store_true", help="只打印，不执行")
    args = ap.parse_args()

    log("=" * 56)
    log("数据更新流水线  %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    log("模式：%s" % ("fast（跳过链接探测）" if args.fast else "全量"))
    log("=" * 56)

    for script, desc, skip_in_fast, timeout in STEPS:
        if args.fast and skip_in_fast:
            log("  [跳过] %s（fast 模式）" % desc)
            continue
        if not run_step(script, desc, timeout, args.dry_run):
            log("\n中断：%s 失败，后续步骤未执行。" % desc)
            return 1

    log("  → 统一版本号与元数据")
    ver = bump_version(args.dry_run)

    log("=" * 56)
    log("完成，当前版本 v%d" % ver)
    log("下一步：git add -A && git commit -m 'data: update' && git push")
    log("=" * 56)
    return 0


if __name__ == "__main__":
    sys.exit(main())
