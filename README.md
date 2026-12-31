<div align="center">

<img src="docs/screenshots/cover.jpg" alt="海大就业导航 · 封面" width="880">

# 海大就业导航 · haida-career

**把广东海洋大学学生的校招信息、宣讲日历和专业对口清单，做进一个纯静态网页里。**

[![Static Site](https://img.shields.io/badge/site-100%25%20static-2ea44f?logo=html5&logoColor=white)](#-快速开始)
[![No Backend](https://img.shields.io/badge/backend-none-0b7285)](#-架构)
[![Zero Dependency](https://img.shields.io/badge/build%20deps-0-5c940d)](#-快速开始)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab?logo=python&logoColor=white)](#-数据流水线)
[![Data 948](https://img.shields.io/badge/data-948%20records-f59e0b)](#-数据)
[![PWA](https://img.shields.io/badge/PWA-ready-6741d9)](#-能做什么)
[![License MIT](https://img.shields.io/badge/license-MIT-blue)](#-许可)

<a href="#-界面预览">界面预览</a> ·
<a href="#-快速开始">快速开始</a> ·
<a href="#-数据流水线">数据流水线</a> ·
<a href="#-部署">部署</a> ·
<a href="#-roadmap">Roadmap</a> ·
<a href="#-合规红线">合规红线</a>

</div>

> **定位：不是招聘网站，是信息导航 + 宣讲日历。**
> 不收简历、不代投、不收学生费用、不收企业发布费。

> [!NOTE]
> 这是一个**学生自建的非官方项目**，与学校、任何企业没有隶属或授权关系。信息聚合自公开渠道（学校就业网、企业官网与官方招聘平台），不转载公告正文；去向以官方为准。

---

## 📸 界面预览

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/home.jpg" alt="首页"><br/><sub><b>首页</b> · 一屏看清 948 条机会、按大类直达、近期宣讲</sub></td>
    <td width="50%"><img src="docs/screenshots/browse.jpg" alt="岗位浏览"><br/><sub><b>岗位浏览</b> · 企业性质 × 地区 × 届别 × 城市 四维筛选，条件自动记住</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/calendar.jpg" alt="宣讲日历"><br/><sub><b>宣讲日历</b> · 按月看全校宣讲会/招聘会，同步就业网</sub></td>
    <td><img src="docs/screenshots/report.jpg" alt="数据观察"><br/><sub><b>数据观察</b> · 由脚本现算生成，不写死数字，包括不好看的</sub></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/share.jpg" alt="我的对口清单"><br/><sub><b>我的对口清单</b> · 输入专业，生成「这个专业在广海能投哪些公司」</sub></td>
    <td><img src="docs/screenshots/coop.jpg" alt="校园合作"><br/><sub><b>校园合作</b> · 可信度凭证与获客入口（宣讲会承办 / 地推 / 社群）</sub></td>
  </tr>
</table>

<p align="center"><sub>截图由项目自行生成（1440×1000 视口，2026-12-31），页面数据截至 2026-12-31。</sub></p>

---

## ✨ 为什么做这个

一个广海学生的真实处境是：

- **信息散**——就业网、企业官网、公众号、群聊、宣讲会，各说各的，没有一个地方能按「我的专业 + 我想去的城市」一次筛清；
- **不知道能投谁**——学了四年水产/轮机/会计，到底对口哪几家公司？问学长学姐只能得零散答案；
- **错过**——宣讲会开着的时候没看见，关了就关了。

这个项目做的事很窄：**把公开信息收拢，按专业重新组织，把时间做成日历，把结论算给你看。**

**它不做什么也很明确**：不投简历、不收费、不删除客观信息、不虚构数据。数据有多粗就写多粗（见 [已知问题](#-已知问题)）。

---

## 🧭 能做什么

| 页面 | 一句话 | 关键能力 |
|---|---|---|
| 🌊 `index.html` | 首页 | 数据总览、按大类直达、企业性质快捷筛选、近期宣讲、合作入口 |
| 🔍 `browse.html` | 岗位浏览 | 按**企业性质 / 地区 / 届别 / 城市**筛选 + 企业名·专业·关键词搜索；支持按专业大类进，也可以直接搜专业名；筛选条件写进 URL，可分享 |
| 🗓️ `calendar.html` | 宣讲日历 | 月历视图，区分宣讲会 / 招聘会 / 线上宣讲；点日期看当天场次与地点 |
| 📊 `report.html` | 数据观察 | 3 个城市吃掉多少机会、民企国企几几开、哪些专业覆盖是空的——由 `build_report.py` 现算 |
| 🎯 `share.html` | 我的对口清单 | 输入专业名（支持 253 个本科专业），生成一张可转发的对口企业清单图 |
| 🤝 `coop.html` | 校园合作 | 宣讲会承办 / 校园地推 / 社群投放 / 大使团队 / 招聘短视频 → 需求表单 |
| 🌱 `about.html` | 关于本站 | 平台说明、数据口径、免责声明 |

其他：

- 📱 **PWA**：Service Worker + manifest，可「添加到主屏幕」；
- 🔗 **无后端埋点**：`js/track.js` 只记动作不记个人信息，默认写 localStorage，可一键导出；
- ♿ **不依赖任何构建工具**：没有 webpack、没有 npm、没有框架——打开就是 HTML/CSS/JS。

---

## 📊 数据

**规模（2026-12-31 定版）**

| 通道 | 条数 | 说明 |
|---|---:|---|
| 校招岗位 `jobs.json` | **875** | 以企业为主体，含届别、意向专业、招聘窗口、行业备注 |
| 实习 `interns.json` | **61** | 日常实习、寒假/暑期实习 |
| 招考 `exams.json` | **12** | 国考、省考、事业单位等 |
| 宣讲与公告 `events.json` | **86** | 宣讲会 / 招聘会 / 线上宣讲，来自学校就业网（只保留在期） |
| **合计** | **948** | 875 + 61 + 12，另有 86 条宣讲与公告 |

**专业体系** `majors.json`：**14 个板块 ← 62 个专业类 ← 253 个本科专业**，每个大类对应站内一个内容板块。

**从数据里算出来的几个数（`report.html` 现算）**

- 湛江本地 **61** 条（6.4%）；广州 + 深圳 + 佛山 + 东莞 + 珠海合计 **393** 条（41.5%）
- 央企 / 国企 **410** 条，其余为民企、外企、编制/公共部门等
- 有 **188** 条（校招 176 + 实习 12）的 `jobLink` 为真：`url` 直达官方招聘页，其余指向企业官网首页

**口径**（都写在 `tools/build_data.py` 里，不是拍脑袋）

- **公司去重**：规范化名称（去括号、去「集团 / 股份 / 有限公司」后缀）后合并；
- **招聘窗口**：把「秋招 9-11 月」这类描述解析成 `windowEnd` 月份整数，`0` = 常年；
- **专业归属**：优先走专业映射，未命中走关键词兜底；
- **过期判定**：采集时点是否已过 `windowEnd` 对应月末；
- **数据字典**：字段含义见 [`docs/DATA.md`](docs/DATA.md)。

---

## 🏗️ 架构

**没有后端，没有数据库，没有构建步骤。** 数据是 JSON，页面是静态文件，线上只有「托管静态文件」这一件事。

```mermaid
flowchart LR
    A["广东海洋大学就业网<br/>gdou.jysd.com 公开列表"] --> B["fetch_jysd.py<br/>抓宣讲会 / 招聘会 / 公告"]
    C["企业官网 / 官方招聘页"] --> D["probe_joblinks.py<br/>并发探测招聘子域名"]
    B --> E["build_data.py<br/>合并 · 公司去重 · 专业映射"]
    D --> E
    E --> F1[("data/jobs.json<br/>875")]
    E --> F2[("data/interns.json<br/>61")]
    E --> F3[("data/exams.json<br/>12")]
    E --> F4[("data/events.json<br/>86")]
    F1 --> G["build_report.py<br/>现算生成 report.html"]
    F1 --> H["浏览器端 app.js<br/>筛选 · 日历 · 对口清单 · 分享图"]
    F2 --> H
    F3 --> H
    F4 --> H
    G --> H

    classDef src fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    classDef py fill:#fff3e0,stroke:#f57c00,color:#7a3e00
    classDef out fill:#e8f5e9,stroke:#388e3c,color:#1b5e20
    class A,C src
    class B,D,E,G py
    class F1,F2,F3,F4,H out
```

**前端**：`js/app.js` 一个文件包办数据加载、筛选、日历与分享；`css/style.css` 通用样式 + `css/portal.css` 首页专用；`sw.js` 做缓存策略（页面/样式走网络优先）。

**为什么坚持纯静态**：部署成本为零（任何静态托管都能跑）、没有运维面、没有学生数据落库（自然也没有数据泄露风险），性能靠浏览器缓存。

---

## 🚀 快速开始

只需要 Python（3.9+），**没有任何依赖要装**。

```bash
git clone https://github.com/3164587947-alt/haida-career.git
cd haida-career
python -m http.server 8780 --bind 127.0.0.1
# 打开 http://127.0.0.1:8780/
```

> [!WARNING]
> 不要用 `file://` 直接双击打开：页面用 `fetch()` 读 `data/*.json`，会被 CORS 拦住导致空白。必须走一个本地 HTTP 服务。
>
> 改完页面看不到效果时按 `Ctrl + Shift + R` 强制刷新——首页注册了 Service Worker。

---

## 🔄 数据流水线

一条命令跑完全流程：

```bash
python tools/update.py            # 全量（含链接探测，约 10 分钟）
python tools/update.py --fast     # 日常用这个，跳过链接探测
python tools/update.py --dry-run  # 只看要跑什么，不执行
```

四步，任一步失败即停（不会带半套数据继续）：

| 步骤 | 脚本 | 做什么 | `--fast` |
|---|---|---|---|
| 1 | `tools/fetch_jysd.py` | 抓学校就业网的宣讲会 / 招聘会 / 公告（列表数据是 base64 + deflate 藏在脚本里的，需要两层解码） | 跑 |
| 2 | `tools/probe_joblinks.py` | 并发探测企业招聘子域名，补 `jobLink`（最慢的一步） | 跳过 |
| 3 | `tools/build_data.py` | 合并源数据（`tools/gen/*.json` + 各类数据整理脚本），规范化公司名去重，生成 `jobs/interns/exams` | 跑 |
| 4 | `tools/build_report.py` | 从 JSON 现算生成 `report.html`，不写死任何数字 | 跑 |

最后 `update.py` 统一把所有页面资源版本号 `?v=N` 加一，并写 `data/meta.json`（版本、更新时间、各通道条数）。

**其他工具**

| 脚本 | 用途 |
|---|---|
| `tools/check_links.py` | 全站外链批量探测，输出失效链接 |
| `tools/data_*.py` | 分行业的数据整理脚本（能源 / 金融 / 科技 / 国企 / 涉海 / 专业映射等） |
| `tools/merge_research.py` | 合并调研得到的企业补充信息 |
| `tools/append_cities.py` | 补 `city` 字段 |
| `tools/csv_to_events.py` | 把表格素材转成 `events.json` |

---

## 🌐 部署

纯静态，整份目录就是成品，任何静态托管都能跑。

### 方式 A：GitHub Pages（仓库已带工作流）

1. 推到本仓库 `main` 分支；
2. 仓库 **Settings → Pages → Build and deployment → Source** 选 **GitHub Actions**；
3. `.github/workflows/deploy-pages.yml` 会在每次 push 后自动发布，线上地址：

```
https://3164587947-alt.github.io/haida-career/
```

### 方式 B：Cloudflare Pages

1. 仓库连到 Cloudflare Pages（Framework preset 选 None）；
2. 构建命令留空，**输出目录填 `/`**；
3. `_headers` 已配好缓存策略（JSON 5 分钟、HTML 不缓存）。

### 定时数据更新

`.github/workflows/update.yml` 已配置：**每天北京时间 06:00**（UTC 22:00）跑一次 `python tools/update.py --fast`，自动 commit + push；也可在 Actions 页手动触发（`workflow_dispatch`）。Pages 收到 push 后自动重新部署。

---

## 📁 目录结构

```text
haida-career/
├── index.html / browse.html / calendar.html        # 三个主入口
├── report.html / share.html / coop.html / about.html
├── css/
│   ├── style.css          # 通用样式（全站）
│   └── portal.css         # 仅首页，后加载
├── js/
│   ├── app.js             # 数据加载 / 筛选 / 日历 / 分享
│   ├── share.js           # 分享图生成（独立 IIFE）
│   └── track.js           # 无后端埋点
├── data/
│   ├── jobs.json          # 校招 875
│   ├── interns.json       # 实习 61
│   ├── exams.json         # 招考 12
│   ├── events.json        # 宣讲会与公告 86
│   ├── majors.json        # 专业映射（14 板块 / 62 类 / 253 专业）
│   └── meta.json          # 版本与计数
├── tools/                 # Python 数据流水线（纯标准库）
├── docs/
│   ├── DATA.md            # 数据字典
│   ├── screenshots/       # README 用的界面截图
│   └── *.md               # 需求 / 变现路径 / 影响力 / 商业模型诊断
├── .github/workflows/     # 定时更新 + GitHub Pages 部署
├── assets/                # 首屏图、二维码
├── sw.js / manifest.webmanifest / _headers / robots.txt / sitemap.xml
└── 本地预览.bat            # Windows 一键起本地服务
```

---

## 🗺️ Roadmap

- [x] 三通道数据（就业 / 实习 / 招考）+ 宣讲日历
- [x] 四维筛选、专业对口清单、可分享清单图
- [x] 纯静态 + PWA + 无后端埋点
- [x] 数据流水线一条命令（含链接探测与报告现算）
- [x] GitHub Actions：每日更新 + Pages 自动部署
- [ ] **为每条记录补岗位名 / JD 摘要 / 学历要求**（现在以企业为主体，缺岗位颗粒度）
- [ ] **真实截止日采集**（现在只有月份窗口，`windowEnd` 是估的）
- [ ] 专业覆盖补齐：法学公管类、传媒艺术类、环境类目前偏空
- [ ] 春招批次重采与「即将截止」提醒
- [ ] 春招前给过期记录加「已过季」标记与一键隐藏
- [ ] 数据贡献入口：允许同学用 Issue 模板提交纠错

---

## ⚠️ 已知问题

坦白讲，这个项目的数据还比较粗：

- **875 条以企业为主体**，缺岗位名、JD、薪资、学历、真实截止日——告诉你「这家公司往年招这个专业」，不等于告诉你「这个岗位现在开着」；
- 约 **80% 记录已过招聘窗口**（2026 秋招已结束，属正常，春招前需要重采）；
- 专业覆盖不均：**法学公管类 12 条、传媒艺术类 10 条、环境类 0 条**；
- 宣讲会数据依赖学校就业网，**时间地点以原站通知为准**；
- Service Worker 对图片走缓存优先，**同名替换图片老用户会看到旧图**，换图须改文件名；
- **ICP 备案未办**，暂不能挂国内域名；
- 首页 4 张轮播图（`assets/hero-1..4.jpg`）为项目自行生成，无第三方版权；换图请保持 `1600×682`、左侧留暗部即可。

---

## 🛡️ 合规红线

| 红线 | 说明 |
|---|---|
| ❌ 不代投简历 | 只提供信息与外链，投递由学生本人完成 |
| ❌ 不收学生费用 | 学生端永久免费，一旦收费就变成中介 |
| ❌ 不按人头抽成 | 无《人力资源服务许可证》，只按「活动执行服务」收费 |
| ❌ 不收企业发布费 | 基础收录永久免费，这是护城河也是信任来源 |
| ❌ 不冒用校名 | 对外表述与实际授权一致，不写「官方」「指定」 |
| ❌ 不虚构数据 | 报告的每个数字都由脚本现算；数据缺就写缺 |

详见 [`docs/变现路径.md`](docs/变现路径.md) 与 [`docs/商业模型诊断.md`](docs/商业模型诊断.md)。

---

## 🤝 参与贡献

欢迎广海的学弟学妹（以及其他学校想搭同类站的同学）：

- 🐛 **发现数据错了 / 链接挂了** → 用 [数据纠错模板](.github/ISSUE_TEMPLATE/data_correction.yml) 提交（公司名 + 问题 + 依据）；
- 💡 **想做新功能** → 开 Issue 聊聊场景，再提 PR；
- 📝 提 PR 前请读 [`CONTRIBUTING.md`](CONTRIBUTING.md)（约定：`shots/` 等过程文件不入库；不编造数据；提交信息用 `feat:` / `fix:` / `data:` / `docs:` / `chore:`）。

> 这个项目不接受「买排名」「删差评」「刷数据」类需求——数据只按事实改。

---

## 📚 文档

| 文件 | 内容 |
|---|---|
| [`docs/DATA.md`](docs/DATA.md) | 数据字典：每个 JSON 的字段、枚举值与口径 |
| [`docs/需求文档.md`](docs/需求文档.md) | 产品需求：定位、用户、功能、数据、验收标准 |
| [`docs/变现路径.md`](docs/变现路径.md) | 四条收入、定价、90 天动作清单 |
| [`docs/影响力路径.md`](docs/影响力路径.md) | 可信度建设、企业痛点、裂变原则 |
| [`docs/商业模型诊断.md`](docs/商业模型诊断.md) | 短板诊断、优先级建议、表达框架 |
| [`CHANGELOG.md`](CHANGELOG.md) | 版本记录 |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | 贡献指南 |
| [`项目交接文档.md`](项目交接文档.md) | 原始交接材料（部分数据已过时，以代码为准） |

---

## 👤 作者

**陈炎坤** · 广东海洋大学经济学 2024 级

- 个人站：<https://chenyankun.pages.dev/>
- 邮箱：<a3164587947@163.com>
- 如果这个项目对你有用，点个 ⭐ 是最大的鼓励；也欢迎在 Issue 里提数据纠错。

---

## 📄 许可

- **代码**（HTML / CSS / JS / Python）：[MIT](LICENSE)
- **数据与文档**（`data/`、`docs/`、各 Markdown）：[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hans) —— 注明来源、不得商用

数据来源为学校就业网及企业公开招聘信息，权利归原权利人所有；如有侵权请邮件联系，会在 3 个工作日内核实处理。
