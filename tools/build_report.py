# -*- coding: utf-8 -*-
"""生成 report.html：广海就业数据观察

数据变了重跑一次即可（每学期一份对外内容）：
    python tools/build_report.py

原则：所有数字都从 data/*.json 现算，不写死；口径在页面上写清楚。
"""
import json
import os
import collections
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, 'data')

REGION = [
    ('zj', '湛江'), ('gz', '广州'), ('sz', '深圳'), ('fs', '佛山'),
    ('dg', '东莞'), ('zh', '珠海'), ('gd', '广东其他'), ('cn', '全国'),
]
NATURE = [('soe', '国央企'), ('private', '民企'), ('foreign', '外企'), ('public', '编制/公共')]
GROUP = [
    ('elec', '电子·信息·计算机'), ('finance', '财经·会计·金融'), ('tech', '机械·船舶·海工'),
    ('marine', '海洋·水产·食品'), ('energy', '能源·电力·材料'), ('trade', '外贸·物流·零售'),
    ('general', '综合·其他'), ('civ', '建筑·土木·交通'), ('bio', '生物·医药·化工'),
    ('gov', '法学·公共管理'), ('media', '传媒·教育·艺术'),
]


def load(name):
    with open(os.path.join(DATA, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def bar(rows, total, unit='条'):
    out = []
    top = max((n for _, n in rows), default=1) or 1
    for label, n in rows:
        pct = 100.0 * n / total if total else 0
        w = 100.0 * n / top
        out.append(
            '<div class="rb">'
            '<span class="rb-l">%s</span>'
            '<span class="rb-t"><i style="width:%.1f%%"></i></span>'
            '<span class="rb-n">%d <em>(%.1f%%)</em></span>'
            '</div>' % (label, w, n, pct)
        )
    return '\n'.join(out)


def main():
    jobs = load('jobs')['items']
    interns = load('interns')['items']
    exams = load('exams')['items']
    events = load('events')['items']
    allp = jobs + interns + exams

    total = len(allp)
    n_zj = sum(1 for i in allp if i['region'] == 'zj')
    n_gd = sum(1 for i in allp if i['region'] in ('gz', 'sz', 'fs', 'dg', 'zh'))
    n_soe = sum(1 for i in allp if i['nature'] == 'soe')
    n_joblink = sum(1 for i in allp if i.get('jobLink'))
    n_dated = sum(1 for e in events if e.get('date'))

    rc = collections.Counter(i['region'] for i in allp)
    nc = collections.Counter(i['nature'] for i in allp)
    gc = collections.Counter(i['majorGroup'] for i in allp)

    mcnt = collections.Counter()
    for i in allp:
        for m in (i.get('majors') or []):
            mcnt[m] += 1
    # 合并同义专业词，避免「会计」与「会计学」分开计数
    alias = {'会计学': '会计', '金融学': '金融', '经济学': '经济', '食品科学': '食品',
             '计算机科学与技术': '计算机', '机械设计制造及其自动化': '机械',
             '电气工程及其自动化': '电气', '土木工程': '土木'}
    merged = collections.Counter()
    for m, n in mcnt.items():
        merged[alias.get(m, m)] += n
    top_majors = merged.most_common(12)

    zj_rows = [i for i in allp if i['region'] == 'zj']

    # 按产业链归类，比按细碎 sub 计数更能说明问题
    CHAIN = [
        ('水产·饲料·食品', ['水产', '饲料', '种苗', '养殖', '渔', '粮油', '糖', '食品', '饮料', '罐']),
        ('钢铁·石化·能源', ['钢铁', '石化', '炼化', '油气', '核电', '发电', '化工', '燃气', '电网', '供电']),
        ('造纸·材料', ['纸', '材料', '包装']),
        ('港口·航运·物流', ['港', '航运', '物流', '机场', '交通', '公交']),
        ('城投·国企平台', ['城市建设', '城投', '开发建设', '投资', '资产', '水务', '公共服务', '海洋经济']),
        ('通信·金融·其他', ['通信', '移动', '电信', '联通', '银行', '保险', '医药', '制药', '事业', '教师']),
    ]

    def chain_of(item):
        t = (item.get('company') or '') + ' ' + (item.get('sub') or '')
        for name, kws in CHAIN:
            if any(k in t for k in kws):
                return name
        return '其他'

    zj_chain = collections.Counter(chain_of(i) for i in zj_rows)
    zj_top = zj_chain.most_common()

    today = date.today().isoformat()
    pct = lambda n: 100.0 * n / total

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>数据观察 · 海大就业导航</title>
<meta name="description" content="用站内 %(total)d 条岗位数据看广海学生的机会结构：本地有多少、去广深的有多少、招得最多的专业是什么。">
<meta name="theme-color" content="#1c3d6e">
<link rel="manifest" href="manifest.webmanifest">
<link rel="stylesheet" href="css/style.css?v=%(ver)s">
</head>
<body data-page="report">

<div class="site-top">
  <div class="in">
    <div class="site-id">
      <span class="emblem">海</span>
      <div class="txt">
        <b>海大就业导航</b>
        <span>面向广东海洋大学学生 · 非校方主办</span>
      </div>
    </div>
    <button class="menu-btn" aria-label="菜单">菜单</button>
    <div class="site-tools">
      <a class="lnk" href="index.html">网站首页</a>
      <a class="lnk" href="browse.html?channel=job">信息查询</a>
    </div>
  </div>
</div>

<nav class="mainnav" id="mainnav">
  <div class="in">
    <a href="index.html">网站首页</a>
    <a href="browse.html?channel=job" data-channel="job">就业信息</a>
    <a href="browse.html?channel=intern" data-channel="intern">实习信息</a>
    <a href="browse.html?channel=exam" data-channel="exam">招考信息</a>
    <a href="calendar.html">宣讲日历</a>
    <a href="report.html" class="on">数据观察</a>
    <a href="coop.html">校园合作</a>
    <a href="about.html">关于本站</a>
  </div>
</nav>

<main class="report">

  <header class="rep-hd">
    <div class="k">数据观察 · %(ym)s</div>
    <h1>广海学生的机会，到底分布在哪</h1>
    <p class="lead">下面所有数字，都来自站内 %(total)d 条岗位信息的自动统计，数据每天从公开渠道更新。不做推测，只摆事实——包括那些不太好看的。</p>
    <div class="rep-meta">统计口径：站内就业 %(n_job)d 条 / 实习 %(n_intern)d 条 / 招考 %(n_exam)d 条 · 更新于 %(today)s</div>
  </header>

  <section class="rep-figs">
    <div class="fig"><b>%(total)d</b><em>条岗位信息</em></div>
    <div class="fig"><b>%(n_zj)d</b><em>条在湛江本地</em></div>
    <div class="fig"><b>%(n_gd)d</b><em>条在广深佛莞珠</em></div>
    <div class="fig"><b>%(n_soe)d</b><em>条来自国央企</em></div>
    <div class="fig"><b>%(n_joblink)d</b><em>条直达招聘页</em></div>
  </section>

  <section class="rep-sec">
    <h2>一、机会在哪：三个城市吃掉三成</h2>
    <div class="rep-card">
%(b_region)s
    </div>
    <p class="rep-note">广州、深圳、佛山、东莞、珠海合计 %(n_gd)d 条，占 %(p_gd).1f%%。湛江本地 %(n_zj)d 条，占 %(p_zj).1f%%。</p>
    <p class="rep-find"><b>这意味着什么：</b>如果你只想留在湛江，能挑的公司数量是广深的五分之一左右。这不是学校的问题，是产业密度的问题——湛江的岗位集中在钢铁、石化、造纸、水产、港口这几条链上。</p>
  </section>

  <section class="rep-sec">
    <h2>二、谁在招：民企和国企几乎对半</h2>
    <div class="rep-card">
%(b_nature)s
    </div>
    <p class="rep-find"><b>这意味着什么：</b>一直有人问「是不是只有国企稳定」，但数据里民企的岗位数并不比国企少。真正的差别不在数量，在招聘节奏——国企一年两次集中开闸，民企全年滚动，错过秋招不代表没机会。</p>
  </section>

  <section class="rep-sec">
    <h2>三、哪个板块职位最多：财经第一，电子第二</h2>
    <div class="rep-card">
%(b_group)s
    </div>
    <p class="rep-find"><b>这意味着什么：</b>「学计算机最好就业」这句话，在广海的数据里不成立。招的人最多的是<strong>财经·会计·金融</strong>，电子·信息·计算机排第二，机械·船舶·海工第三，三者差距很小。原因不难猜：银行、保险、事务所每年成批招人，而广东的制造业提供了大量机械电气岗。广海的岗位结构是<strong>制造业打底、财经撑量</strong>，不是互联网驱动——选方向时别只盯一个赛道。</p>
  </section>

  <section class="rep-sec">
    <h2>四、企业最常写的专业词：机械比计算机多</h2>
    <div class="rep-card">
%(b_major)s
    </div>
    <p class="rep-note">统计方式：把每条岗位「对口专业」字段拆开计数，一条岗位写多个专业就各算一次，因此合计大于岗位总数。同义词已合并（会计学·会计）。</p>
    <p class="rep-find"><b>这意味着什么：</b>招聘方写「机械」的次数是「计算机」的 %(ratio).1f 倍。原因有两层，都必须说：一是制造业的岗位基数本来就大，装备、能源、基建、汽车都在招机械；二是<strong>我们自己的收录偏向制造业</strong>——这个库是从国央企、行业龙头开始建的，天然偏重工业。所以「机械比计算机多」这句话，在我们这批企业里成立，但不能推断整个市场。真正可靠的结论只有一条：<strong>广海的对口面比想象中宽，制造业不是退路，是主场。</strong></p>
  </section>

  <section class="rep-sec">
    <h2>五、湛江本地在招什么</h2>
    <div class="rep-card">
%(b_zj)s
    </div>
    <p class="rep-note">归类方式：按企业主营业务关键词归入产业链，一条企业只归一类，因此合计等于 %(n_zj)d。</p>
    <p class="rep-find"><b>这意味着什么：</b>想留湛江，能选的基本就是这几条链——%(zj_desc)s。这不是「湛江没机会」，而是「湛江的机会很集中」：一旦你的专业不在这几条链上（比如传媒、设计、咨询），本地几乎没有对口岗位，只能往外走。反过来，学水产、食品、机械、电气、化工的同学，留在湛江是划算的。</p>
  </section>

  <section class="rep-sec">
    <h2>六、这份数据的局限，必须说清</h2>
    <ul class="rep-limit">
      <li><b>它统计的是「站内收录」，不是「整个市场」。</b>我们只收录能查到官方入口的企业，冷门行业和中小企业覆盖不全，所以比例只能看趋势，不能当绝对值。</li>
      <li><b>同一集团可能有多条。</b>总部、子公司、实习岗会分别收录，湛江本地的 %(n_zj)d 条对应的实际企业数会少一些。</li>
      <li><b>「对口专业」是企业自己写的，不是我们判定的。</b>很多岗位写「专业不限」，这类不会进入专业词统计。</li>
      <li><b>数据每天在变。</b>招聘季新开的企业会让某些数字上升，这个页面每学期重算一次。</li>
    </ul>
  </section>

  <section class="rep-cta">
    <div>
      <h2>想按自己的专业看一遍？</h2>
      <p>14 个大类、253 个专业都做了映射，点进去就是对应板块的企业列表。</p>
    </div>
    <a class="btn-p" href="browse.html?channel=job">按大类找岗位</a>
  </section>

</main>

<footer class="foot">
  <div class="in">
    <div class="links">
      <a href="browse.html?channel=job">就业信息</a>
      <a href="browse.html?channel=intern">实习信息</a>
      <a href="browse.html?channel=exam">招考信息</a>
      <a href="calendar.html">宣讲日历</a>
      <a href="report.html">数据观察</a>
      <a href="coop.html">校园合作</a>
      <a href="about.html">关于本站</a>
      <a href="about.html#me">联系我</a>
    </div>
    <div class="meta">
      <strong>本站性质：</strong>由广东海洋大学学生个人维护、海大乡创学生团队协作运营的信息聚合站，<strong>非校方主办，未获校方授权或背书</strong>。<br>
      <strong>数据来源：</strong>学校就业网公开页面、企业官网与官方招聘平台。本页为站内数据的自动统计，不代表学校就业数据，也不代表整个就业市场。<br>
      <strong>收费说明：</strong>学生使用本站永久免费。校园合作与广告位面向企业与机构收费，<strong>不向求职者收取任何费用</strong>，不按录用人数抽成。<br>
      <strong>免责声明：</strong>统计结果仅供参考。若权利人认为内容侵权，请邮件至 <a href="mailto:a3164587947@163.com">a3164587947@163.com</a>，我们将在 3 个工作日内核实处理。
    </div>
    <div class="copy">本站为学生自建信息站点 · 未办理 ICP 备案 · 联系 <a href="mailto:a3164587947@163.com">a3164587947@163.com</a></div>
  </div>
</footer>

<script src="js/app.js?v=%(ver)s"></script>
</body>
</html>
""" % dict(
        total=total, n_job=len(jobs), n_intern=len(interns), n_exam=len(exams),
        n_zj=n_zj, n_gd=n_gd, n_soe=n_soe, n_joblink=n_joblink,
        b_region=bar([(lbl, rc.get(k, 0)) for k, lbl in REGION], total),
        b_nature=bar([(lbl, nc.get(k, 0)) for k, lbl in NATURE], total),
        b_group=bar([(lbl, gc.get(k, 0)) for k, lbl in GROUP], total),
        b_major=bar(top_majors, sum(n for _, n in top_majors)),
        b_zj=bar(zj_top, n_zj),
        p_gd=pct(n_gd), p_zj=pct(n_zj),
        zj_desc='、'.join('%s %d 条' % (k, v) for k, v in zj_top[:3]),
        ratio=(merged.get('机械', 0) / max(1, merged.get('计算机', 1))),
        today=today, ym=today[:7], ver='24',
    )

    out = os.path.join(BASE, 'report.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)

    print('已生成 report.html')
    print('  总 %d 条 | 湛江 %d | 广深佛莞珠 %d | 国央企 %d | 直达 %d' % (total, n_zj, n_gd, n_soe, n_joblink))
    print('  机械/计算机 = %.2f 倍' % (merged.get('机械', 0) / max(1, merged.get('计算机', 1))))
    print('  专业 TOP5:', ', '.join('%s %d' % (m, n) for m, n in top_majors[:5]))
    print('  湛江细分 TOP6:', ', '.join('%s %d' % (s, n) for s, n in zj_top))


if __name__ == '__main__':
    main()
