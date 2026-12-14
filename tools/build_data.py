#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并所有源数据，生成前端读取的 jobs.json / interns.json / exams.json"""

import json
import re
import os
import sys
from collections import Counter
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools"))
DATA = os.path.join(BASE, "data")

import data_soe1, data_soe2, data_fin, data_marine, data_tech, data_major, data_intern, data_intern2, data_exam
try:
    import data_leaders
except ImportError:
    data_leaders = None

# 由 probe_joblinks.py 探测确认的官方招聘入口（id -> url）
try:
    from job_links import LINKS as JOB_LINKS
except ImportError:
    JOB_LINKS = {}

# ---------- 地区 ----------
REGION = {
    "zj": "湛江", "gz": "广州", "sz": "深圳", "fs": "佛山",
    "dg": "东莞", "zh": "珠海", "gd": "广东其他", "cn": "全国",
}

# ---------- 专业群精确映射（按 sub 字段） ----------
MAJOR = {
    # 能源 / 电力 / 石化 / 建筑 / 冶金 → tech
    "能源油气": "tech", "核电": "tech", "电网": "tech", "煤电": "tech", "发电": "tech",
    "水电新能源": "tech", "石化": "tech", "建筑工程": "tech", "基建": "tech",
    "港航基建": "tech", "水利新能源": "tech", "电力工程": "tech", "冶金工程": "tech",
    "水利水电": "tech", "电力新能源": "tech", "电力环保": "tech", "钢铁制造": "tech",
    "水泥建材": "tech", "建材": "tech", "化工新材料": "tech", "输配电设备": "tech",
    "工程机械": "tech", "重型装备": "tech", "电力装备": "tech", "轨道交通装备": "tech",
    "发动机": "tech", "船用发动机": "tech", "船舶制造": "tech", "船舶军工": "tech",
    "船舶修造": "tech", "海工装备": "tech", "港口机械": "tech", "集装箱·海工": "tech",
    "海上风电": "tech", "风电": "tech", "风电装备": "tech", "锂电池": "tech",
    "工业自动化": "tech", "激光装备": "tech", "航空航天": "tech", "通用航空": "tech",
    "航天": "tech", "轨道交通": "tech", "高速公路": "tech", "交通基建": "tech",
    "铁路": "tech", "汽车": "tech", "新能源汽车": "tech", "汽车零部件": "tech",
    "小家电": "tech", "家电": "tech", "家电·世界500强": "tech", "面板家电": "tech",
    "造纸": "tech", "特种纸": "tech", "矿山": "tech", "矿业电子": "tech",
    "轻工制造": "tech", "轻工日化": "tech", "纺织": "tech", "纺织贸易": "tech",
    "环保": "tech", "环保制造": "tech", "水务环保": "tech", "燃气": "tech",
    "海洋经济": "tech", "综合": "general", "综合央企": "general",

    # 通信 / 电子 / 软件 → elec
    "通信运营": "elec", "通信基础设施": "elec", "通信设备": "elec", "通信·终端": "elec",
    "互联网": "elec", "软件": "elec", "企业软件": "elec", "软件办公": "elec",
    "网络安全": "elec", "集成电路制造": "elec", "PCB 封装基板": "elec",
    "覆铜板": "elec", "PCB": "elec", "显示面板": "elec", "消费电子": "elec",
    "消费电子代工": "elec", "无人机": "elec", "医疗器械": "elec",
    "游戏": "elec", "电商": "elec", "跨境电商": "elec", "智慧交通": "elec",
    "金融科技设备": "elec",

    # 财经商科 → finance
    "四大·审计咨询": "finance", "国内八大·审计": "finance", "内资百强·审计": "finance",
    "四大·审计税务": "finance", "券商·总部广州": "finance", "券商·招商局体系": "finance",
    "券商·头部": "finance", "券商·金融科技": "finance", "券商·投行": "finance",
    "券商·总部深圳": "finance", "券商·平安系": "finance", "券商": "finance",
    "保险金融": "finance", "保险": "finance", "公募基金": "finance",
    "咨询·MBB": "finance", "咨询·战略": "finance", "咨询·IT咨询": "finance",
    "快消·管培": "finance", "快消·美妆": "finance", "快消·食品": "finance",
    "快消·饮料": "finance", "快消": "finance", "银行": "finance",
    "政策性金融": "finance", "投资": "finance", "创投": "finance",
    "要素交易": "finance", "工业投资": "finance", "地产": "finance",
    "地产综合": "finance", "保障房": "finance", "商贸物流": "general",

    # 海洋 / 水产 / 食品 → marine
    "远洋渔业": "marine", "水产加工·湛江": "marine", "水产饲料·湛江": "marine",
    "水产饲料·光伏": "marine", "饲料·养殖": "marine", "饲料养殖": "marine",
    "特种水产饲料": "marine", "水产种苗": "marine", "水产加工": "marine",
    "海参养殖": "marine", "畜禽养殖": "marine", "生猪养殖": "marine",
    "农牧食品": "marine", "乳制品": "marine", "食品综合": "marine",
    "食品流通": "marine", "食品餐饮": "marine", "饮料": "marine",
    "方便食品": "marine", "速冻食品": "marine", "休闲食品": "marine",
    "啤酒酿造": "marine", "调味品": "marine", "粮油食品": "marine",
    "粮油加工": "marine", "粮食储备": "marine", "农产品流通": "marine",
    "农业": "marine", "制糖": "marine",

    # 综合 / 文法 / 管理 → general
    "航运物流": "general", "港口运营": "general", "港口物流": "general",
    "航运港口": "general", "航运": "general", "机场运营": "general",
    "邮政物流": "general", "物流": "general", "旅游免税": "general",
    "文旅地产": "general", "旅游酒店": "general", "文旅": "general",
    "出版传媒": "general", "外语": "general", "城市建设": "general",
    "园区开发": "general", "公共交通": "general", "外贸制造业": "general",
    "水务地产": "general", "水务": "general", "公路": "general",
    "医药": "general", "医药/机床": "general",
    # 餐饮现制饮品属门店运营，不按食品饮料归到 marine
    "现制饮品": "general", "咖啡茶饮": "general", "餐饮连锁": "general",

    # 实习专区专用
    "会计师事务所": "finance", "证券": "finance", "律师": "general",
    "四大·寒假实习": "finance", "四大·暑期实习": "finance",
    "八大·寒假实习": "finance", "八大·暑期实习": "finance",
    "通用": "general", "公共部门": "general", "市场营销": "general",
    "海洋科研": "marine", "水产": "marine", "船舶": "tech",
    "食品": "marine", "装备制造": "tech", "公益": "general",
    "法律服务": "general", "传媒": "general", "国企": "general",
}

# ---------- 细分扩容（2026-12-10）----------
# 原来 5 组太笼统：律所、药企、传媒、外语、零售全塞进 general，
# 学生按自己的专业找不到对应板块。这里拆出 6 个新组。
MAJOR.update({
    # 建筑 · 土木 · 交通 · 地产
    "建筑工程": "civ", "基建": "civ", "港航基建": "civ", "交通基建": "civ",
    "高速公路": "civ", "城市建设": "civ", "地产": "civ", "地产综合": "civ",
    "保障房": "civ", "园区开发": "civ", "水务地产": "civ", "公路": "civ",
    "轨道交通": "civ", "铁路": "civ", "公共交通": "civ",
    "水利水电": "civ", "水利新能源": "civ",

    # 能源 · 电力 · 材料 · 矿冶
    "能源油气": "energy", "核电": "energy", "电网": "energy", "煤电": "energy",
    "发电": "energy", "石化": "energy", "电力工程": "energy", "电力新能源": "energy",
    "电力环保": "energy", "电力装备": "energy", "海上风电": "energy", "风电": "energy",
    "风电装备": "energy", "锂电池": "energy", "输配电设备": "energy",
    "钢铁制造": "energy", "冶金工程": "energy", "水泥建材": "energy", "建材": "energy",
    "化工新材料": "energy", "水务": "energy", "水务环保": "energy", "燃气": "energy",
    "环保": "energy", "环保制造": "energy", "造纸": "energy", "特种纸": "energy",

    # 生物 · 医药 · 化工 · 器械
    "医药": "bio", "医药/机床": "bio", "血液制品": "bio", "制剂·生物药": "bio",
    "疫苗": "bio", "医疗器械": "bio", "医药集团": "bio", "连锁药店": "bio",

    # 外贸 · 物流 · 供应链 · 零售 · 餐饮酒店
    "航运物流": "trade", "港口运营": "trade", "港口物流": "trade",
    "航运港口": "trade", "航运": "trade", "机场运营": "trade",
    "邮政物流": "trade", "物流": "trade", "商贸物流": "trade",
    "外贸制造业": "trade", "跨境电商": "trade", "商超卖场": "trade",
    "社区零售": "trade", "现制饮品": "trade", "咖啡茶饮": "trade",
    "餐饮连锁": "trade", "正餐火锅": "trade", "连锁酒店": "trade",
    "旅游免税": "trade", "旅游酒店": "trade",

    # 法学 · 公共管理 · 编制 · 公益
    "律所·红圈": "gov", "法律服务": "gov", "律师": "gov",
    "公共部门": "gov", "公共事业·省属国企": "gov", "公益": "gov",

    # 传媒 · 教育 · 艺术 · 设计
    "传媒·报业": "media", "出版传媒": "media", "传媒": "media",
    "文旅": "media", "文旅地产": "media",
})

DEFAULT_MAJOR = "general"



# 已查证的官网域名修正（原猜测域名解析失败）
URL_FIX = {
    "gdgx": "https://www.gdghg.com",
    "gdgy": "https://www.gdguangye.com",
    "gzjz": "https://www.gzmcg.com",
    "pwc": "https://www.pwccn.com",
    "it-big4-winter": "https://www.pwccn.com",
    "daxin": "https://www.daxincpa.com",
    "haodangjia": "https://sdhaodangjia.com",
    "yjy": "https://www.yanjinpuzi.com",
    "pci": "https://www.pcitech.com",
    "lr028": "https://www.sanquan.com",
    "lr038": "http://jnshipyard.cssc.net.cn",
    "lr129": "https://www.jma-aluminum.com"
}


# 精确映射未命中时的关键词兜底（顺序即优先级）
KEYWORDS = [
    ("marine", ["水产", "饲料", "渔业", "养殖", "种苗", "食品", "乳", "粮油", "油脂",
                "啤酒", "饮料", "饮品", "白酒", "调味", "速冻", "休闲食品", "零食",
                "农牧", "制糖", "肉制品", "烘焙", "农业", "种业", "屠宰"]),
    ("elec", ["半导体", "晶圆", "封测", "面板", "PCB", "覆铜板", "互联网", "软件",
              "通信", "网安", "网络安全", "游戏", "电商", "电子", "芯片", "显示",
              "人工智能", "直播", "云计算", "数据", "存储", "模拟", "IC设计", "声学",
              "运营商", "基带", "SoC", "元件", "智能硬件", "安防", "光缆", "光纤",
              "LED", "FPC", "软板", "封装", "大模型", "终端", "机器人", "机器视觉"]),
    ("finance", ["会计", "审计", "券商", "证券", "银行", "保险", "基金", "咨询",
                 "快消", "金融", "投资", "资本", "租赁", "事务所", "信托", "期货",
                 "AMC", "资产管理", "理财", "支付", "评级", "创投", "地产", "保理",
                 "八大", "四大", "精算"]),
    ("tech", ["船", "港机", "海工", "钻井", "风电", "机械", "装备", "电力", "能源",
              "钢", "化工", "建筑", "土木", "轨交", "轨道", "车", "发动机", "材料",
              "纺", "环保", "水泥", "冶", "燃", "水务", "给排水", "重工", "设备",
              "制冷", "造纸", "制浆", "轻化", "电缆", "塔筒", "单桩",
              "光伏", "电池", "储能", "化纤", "有色", "矿产", "铝",
              "煤炭", "炼化", "石化", "电气", "家电", "基建", "铁路", "航空", "航天",
              "矿业", "建材", "油气", "发电", "输变电"]),
]


# 新组的兜底关键词，插在最前面以保证优先级
KEYWORDS[:0] = [
    ("bio", ["制药", "医药", "药业", "生物", "疫苗", "制剂", "血液制品", "基因",
             "诊断", "医疗器械", "医疗", "CRO", "CDMO", "原料药", "发酵", "化学制药",
             "创新药", "第三方检测", "检测"]),
    ("gov", ["律所", "律师", "法律服务", "公共管理", "编制", "公益", "社会工作",
             "事业单位", "公务员", "选调"]),
    ("media", ["传媒", "报业", "出版", "广电", "新闻", "广告", "影视", "文化传播",
               "教育", "培训", "视觉传达", "平面设计", "环境设计", "产品设计",
               "艺术", "音乐", "舞蹈", "美术", "新媒体", "内容运营"]),
    ("trade", ["物流", "快递", "航运", "港口", "机场", "邮政", "外贸", "进出口",
               "跨境", "零售", "商超", "卖场", "餐饮", "火锅", "茶饮", "咖啡",
               "酒店", "免税", "旅游", "供应链", "仓储", "货代",
               "服饰", "服装", "鞋", "美妆", "日化", "清洁", "家居", "便利店",
               "卤味", "连锁门店"]),
    ("civ", ["建筑", "土木", "施工", "基建", "地产", "置业", "物业", "市政",
             "路桥", "轨道", "地铁", "水利", "测绘", "监理", "设计院", "给排水",
             "公交", "市政", "园林"]),
    ("energy", ["电网", "电力", "发电", "核电", "风电", "光伏", "储能", "石化",
                "石油", "燃气", "煤炭", "冶金", "钢铁", "有色", "材料", "电池",
                "环保", "化工", "水泥", "造纸"]),
]


def major_of(sub):
    if sub in MAJOR:
        return MAJOR[sub]
    for group, keys in KEYWORDS:
        for k in keys:
            if k in sub:
                return group
    return DEFAULT_MAJOR


def name_key(name):
    """公司名归一化，用于识别同一家企业的重复录入。

    去掉括号补充说明（「中国石油（校招入口）」→「中国石油」）、
    去掉「集团/股份/有限公司」等后缀，压缩空白。
    """
    s = re.sub(r"[（(][^）)]*[）)]", "", name or "")
    s = re.sub(r"(集团)?(股份)?(有限)?(责任)?公司$", "", s)
    s = re.sub(r"(集团|股份|总公司)$", "", s)
    s = re.sub(r"\s+", "", s)
    return s.upper()


def merge_into(base, other):
    """把重复项 other 合并进 base：招聘链接优先、备注取长的、标签合并。"""
    # 展示名取更干净的那个（不带括号补充说明的优先）
    if ("（" in base["company"] or "(" in base["company"]) and \
       not ("（" in other["company"] or "(" in other["company"]):
        base["company"] = other["company"]
    elif len(other["company"] or "") < len(base["company"] or ""):
        base["company"] = other["company"]

    # 招聘页优先于公司首页
    if other["jobLink"] and not base["jobLink"]:
        base["url"] = other["url"]
        base["jobLink"] = True
    elif other["jobLink"] == base["jobLink"] and (other["url"] or "") and not (base["url"] or ""):
        base["url"] = other["url"]

    # 备注取信息量更大的一条
    if len(other["note"] or "") > len(base["note"] or ""):
        base["note"] = other["note"]

    # 细分领域取更具体的（更长的通常更具体）
    if len(other["sub"] or "") > len(base["sub"] or ""):
        base["sub"] = other["sub"]
        base["majorGroup"] = other["majorGroup"]

    # 城市/地区：优先取有值的
    for f in ("city", "region", "window", "nature"):
        if not base.get(f) and other.get(f):
            base[f] = other[f]

    # 集合类字段取并集
    for f in ("majors", "tags", "grades"):
        merged = list(dict.fromkeys((base.get(f) or []) + (other.get(f) or [])))
        base[f] = merged

    return base


def load_gen(channel="job"):
    """读取 tools/gen/*.json（分行业扩充的企业数据）并转成源数据元组。"""
    gendir = os.path.join(BASE, "tools", "gen")
    if not os.path.isdir(gendir):
        return []
    rows = []
    for fn in sorted(os.listdir(gendir)):
        if not fn.endswith(".json"):
            continue
        p = os.path.join(gendir, fn)
        try:
            arr = json.load(open(p, encoding="utf-8"))
        except (ValueError, OSError) as e:
            print(f"  ! {fn} 读取失败: {e}", file=sys.stderr)
            continue
        for d in arr:
            rows.append((
                d["id"], d["company"], d.get("sub", ""),
                d.get("region", "cn"), d.get("city", ""),
                d.get("grades", "2027,2028"), d.get("majors", ""),
                d.get("window", ""), d.get("url", ""), d.get("note", ""),
                d.get("tags", ""), d.get("nature", "private"),
            ))
        print(f"  + {fn:16s} {len(arr):3d} 条")
    return rows



def window_end(text):
    """从「秋招 9-11 月」这类文本里取出窗口结束月（整数，1-12）。
    取不到返回 0。仅用于「往年规律提醒」，不是官方截止日期。"""
    if not text:
        return 0
    t = str(text).replace("－", "-").replace("—", "-")
    seg = t.split("/")[0].split("，")[0]
    m = re.search(r"(\d{1,2})\s*[-~～至]\s*(\d{1,2})\s*月", seg)
    if m:
        end = int(m.group(2))
        return end if 1 <= end <= 12 else 0
    m = re.search(r"(\d{1,2})\s*月", seg)
    if m:
        end = int(m.group(1))
        return end if 1 <= end <= 12 else 0
    return 0


def build(rows, channel):
    out = []
    seen = set()
    by_name = {}
    merged = 0

    for r in rows:
        if len(r) == 12:
            iid, name, sub, region, city, grades, majors, window, url, note, tags, nature = r
            level = ""
        else:
            iid, name, sub, region, city, grades, majors, window, url, note, tags, nature, level = r

        if iid in seen:
            print(f"  ! 重复 id: {iid}", file=sys.stderr)
            continue
        seen.add(iid)

        item = {
            "id": iid,
            "company": name,
            "sub": sub,
            "channel": channel,
            "majorGroup": major_of(sub),
            "nature": nature,
            "region": region,
            "city": city,
            "grades": [g.strip() for g in grades.split(",") if g.strip()],
            "majors": [m.strip() for m in majors.split("/") if m.strip()],
            "window": window,
            "windowEnd": window_end(window),
            "url": url,
            "note": note,
            "tags": [t.strip() for t in tags.split(",") if t.strip()],
        }
        if iid in URL_FIX:
            item["url"] = URL_FIX[iid]
        # 标记该链接是否为官方招聘页（而非公司首页）
        _u = item["url"] or ""
        item["jobLink"] = bool(re.search(
            r"(zhaopin|job\.|jobs\.|career|talent|hr\.|campus|join\.|maker\.|recruit|/careers|/join)", _u, re.I))
        # 探测确认过的招聘入口优先级最高
        if iid in JOB_LINKS:
            item["url"] = JOB_LINKS[iid]
            item["jobLink"] = True
        if level:
            item["level"] = level

        key = name_key(name)
        if key and key in by_name:
            # 同一家企业已收录过：合并，不再新增一行
            merge_into(by_name[key], item)
            merged += 1
            continue

        by_name[key] = item
        out.append(item)

    if merged:
        print(f"  · 合并重复企业 {merged} 条", file=sys.stderr)
    return out


def main():
    rows = (data_soe1.ROWS + data_soe2.ROWS + data_fin.ROWS
            + data_marine.ROWS + data_tech.ROWS + data_major.ROWS)
    if data_leaders:
        rows = rows + data_leaders.ROWS
    print("读取分行业扩充数据：")
    rows = rows + load_gen()
    jobs = build(rows, "job")
    interns = build(data_intern.ROWS + data_intern2.ROWS, "intern")
    exams = build(data_exam.ROWS, "exam")

    def dump(name, channel, label, items):
        p = os.path.join(DATA, name)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"channel": channel, "label": label,
                       "updated": datetime.now().strftime("%Y-%m-%d"),
                       "items": items}, f, ensure_ascii=False, indent=1)
        print(f"  {name:15s} {len(items):4d} 条")

    print("生成数据：")
    dump("jobs.json", "job", "就业", jobs)
    dump("interns.json", "intern", "实习", interns)
    dump("exams.json", "exam", "招考", exams)

    total = len(jobs) + len(interns) + len(exams)
    print(f"\n合计 {total} 条")

    print("\n按专业群：", dict(Counter(i["majorGroup"] for i in jobs)))
    print("按性质：  ", dict(Counter(i["nature"] for i in jobs)))
    print("按地区：  ", dict(Counter(i["region"] for i in jobs)))
    print("\n实习专业群：", dict(Counter(i["majorGroup"] for i in interns)))
    print("实习门槛：  ", dict(Counter(i.get("level", "-") for i in interns)))


if __name__ == "__main__":
    main()
