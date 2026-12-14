# 海大就业导航

面向广东海洋大学学生的校招信息聚合站。纯静态，无框架，无后端。

> **定位**：不是招聘网站，是**信息导航 + 宣讲日历**。不收简历、不代投、不收学生费用。
> 商业侧走校园执行服务（宣讲会承办、地推、社群），网站是可信度凭证与获客入口。

---

## 三步跑起来（换机器 / 重新部署都用这份）

```bash
git clone https://github.com/3164587947-alt/haida-career.git
cd haida-career
python -m http.server 8780 --bind 127.0.0.1
```

浏览器开 `http://127.0.0.1:8780/`。**只需要 Python，没有任何依赖要装。**

> 别用 `file://` 打开，`fetch` 会被 CORS 拦，页面空白。

要部署，整份目录就是成品（纯静态），见下面「部署」。

---

## 现在能做什么

| 页面 | 作用 |
|---|---|
| `index.html` | 首页：数据总览、专业入口、近期宣讲、合作入口 |
| `browse.html` | 岗位浏览：按专业大类 / 地区 / 企业性质三维筛选 |
| `calendar.html` | 宣讲日历：按月查看，可选企业做截止提醒 |
| `about.html` | 关于：平台说明、合作方式四档、联系方式 |
| `coop.html` | 校园合作（**商业落地页**）：能力清单、流程、需求表单、二维码 |
| `report.html` | 数据报告：由 `build_report.py` 现算生成，不写死数字 |
| `share.html` | 分享页：生成个人对口清单图片 |

**数据规模**（2026-12 定版）：948 条 = 875 校招岗位 + 61 实习 + 12 招考，另有 107 条宣讲会与公告。

---

## 目录结构

```
.
├── index.html / browse.html / calendar.html
├── about.html / coop.html / report.html / share.html
├── css/
│   ├── style.css        通用样式
│   └── portal.css       仅首页，后加载（优先级高于 style.css）
├── js/
│   ├── app.js           主逻辑：数据加载、筛选、日历、分享
│   ├── share.js         分享图生成（独立 IIFE，避免与 app.js 冲突）
│   └── track.js         轻量埋点：page_view / out_link / contact_*
├── data/
│   ├── jobs.json        校招岗位（875）
│   ├── interns.json     实习（61）
│   ├── exams.json       招考（12）
│   ├── events.json      宣讲会与公告（107）
│   ├── majors.json      专业体系：62 专业类 / 253 专业 / 11 板块 / 14 大类
│   └── meta.json        版本与计数（由 update.py 生成）
├── assets/              图片、二维码
├── tools/               数据抓取与构建脚本（Python）
├── docs/                内部文档：需求、变现路径、影响力路径、商业模型诊断
├── sw.js                Service Worker：页面/样式/脚本走网络优先
└── manifest.webmanifest PWA 配置
```

---

## 本地预览

```bash
cd haida-career
python -m http.server 8780 --bind 127.0.0.1
```

打开 http://127.0.0.1:8780/

> 不要用 `file://` 直接打开，`fetch` 会被 CORS 拦住，页面空白。

改完页面如果看不到效果，先 `Ctrl + Shift + R` 强刷 —— 首页注册了 Service Worker。

---

## 数据更新

一条命令跑完全流程：

```bash
python tools/update.py           # 全量（含链接探测，约 10 分钟）
python tools/update.py --fast    # 日常用这个，跳过链接探测
python tools/update.py --dry-run # 只看要跑什么，不执行
```

流水线四步，任一失败即停：

1. `fetch_jysd.py` —— 抓学校就业网的宣讲会与招聘公告
2. `probe_joblinks.py` —— 并发探测企业招聘子域名（最慢，`--fast` 跳过）
3. `build_data.py` —— 合并源数据，按规范化公司名去重，生成三个 JSON
4. `build_report.py` —— 从 JSON 现算生成 `report.html`，不写死数字

最后统一 bump 所有页面的 `?v=N` 并写 `data/meta.json`。

### 数据口径

- **公司去重**：按规范化名称（去括号、去「集团/股份/有限公司」后缀）
- **招聘窗口**：`windowEnd` 由「秋招 9-11 月」这类描述解析成月份整数，0 = 常年
- **专业分层**：优先用 `MAJOR` 映射，未命中走 `KEYWORDS` 兜底
- **过期判定**：采集时点是否已过 `windowEnd` 对应月末

---

## 部署

纯静态，任何静态托管都能跑。推荐 Cloudflare Pages：

1. 仓库连到 Cloudflare Pages
2. 构建命令留空，输出目录填 `/`
3. `_headers` 已配好缓存策略（JSON 5 分钟，HTML 不缓存）

### 定时更新（GitHub Actions）

`.github/workflows/update.yml` 已配置：每天北京时间 06:00 跑 `update.py --fast`，自动 commit + push，Pages 收到 push 后自动部署。

也可在仓库 Actions 页面手动触发（`workflow_dispatch`）。

---

## 埋点

`js/track.js`，零后端：

- 记录 `page_view` / `out_link` / `contact_mail` / `contact_tel`
- 默认写 localStorage（最多 2000 条）
- 导出：任意页面加 `?track=export` 下载 JSON
- 接后端：设置 `window.HC_TRACK_ENDPOINT = 'https://...'` 即自动上报，前端不用改

**只记动作，不记任何个人信息。**

---

## 合规红线

| 红线 | 说明 |
|---|---|
| 不代投简历 | 只提供信息与外链，投递由学生自己完成 |
| 不收学生费用 | 学生端永久免费，一旦收费就变成中介 |
| 不按人头抽成 | 无《人力资源服务许可证》，只按「活动执行服务」收费 |
| 不收企业发布费 | 基础收录永久免费，这是护城河 |
| 不冒用校名 | 对外表述需与实际授权一致 |

详见 `docs/变现路径.md` 与 `docs/商业模型诊断.md`。

---

## 已知问题

- **ICP 备案未办**，暂不能挂国内域名
- 首页 4 张轮播图（`assets/hero-1..4.jpg`）为本项目自行生成，**无第三方版权**；如需更换，保留 `1600×682`、左侧留暗部即可（原图源在 `_hero_src/`，未入库）
- 法学公管类 12 条、传媒艺术类 10 条、环境类 0 条，专业覆盖偏空
- 875 条记录以企业为主体，**缺岗位名、JD、薪资、学历、真实截止日**
- 约 80% 记录已过招聘窗口（2026 秋招已结束，属正常，春招前需重采）
- Service Worker 图片走缓存优先，同名替换后老用户看到旧图，换图须改文件名

---

## 文档

| 文件 | 内容 |
|---|---|
| `docs/需求文档.md` | 产品需求：定位、用户、功能、数据、验收标准 |
| `docs/变现路径.md` | 四条收入、定价、90 天动作清单 |
| `docs/影响力路径.md` | 可信度建设、企业痛点、裂变原则 |
| `docs/商业模型诊断.md` | 短板诊断、优先级建议、表达框架 |
| `项目交接文档.md` | 原始交接材料（部分数据已过时） |
