# 数据字典

所有数据都在 `data/` 下，**静态 JSON，没有数据库**。除 `majors.json` 与 `meta.json` 外，其余文件都是同一种信封结构：

```json
{
  "channel": "job",
  "label": "就业",
  "updated": "2026-12-10",
  "items": [ /* 记录数组 */ ]
}
```

| 文件 | `channel` | 条数（2026-12-31） | 说明 |
|---|---|---:|---|
| `jobs.json` | `job` | 875 | 校招岗位（以企业为主体） |
| `interns.json` | `intern` | 61 | 实习 |
| `exams.json` | `exam` | 12 | 招考 |
| `events.json` | `event` | 86 | 宣讲会 / 招聘会 / 线上宣讲 / 招聘公告（只保留在期，过期的会被流水线清掉） |
| `majors.json` | — | — | 专业体系映射（14 板块 / 62 类 / 253 专业） |
| `meta.json` | — | — | 版本号、更新时间、各通道计数 |
| `events.csv` / `events.backup.json` | — | — | 手工整理素材与备份，页面不读取 |

> 修改数据请走 `tools/` 下的脚本，直接手改 `data/*.json` 会在下一次 `update.py` 时被覆盖。

---

## 1. 岗位记录（`jobs` / `interns` / `exams` 共用）

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | 记录唯一标识（英文短 slug，如 `cnooc`、`it-pwc-winter`） |
| `company` | string | 企业 / 项目名称（实习生可能带岗位说明，如 `普华永道 PwC · 寒假实习（审计助理）`） |
| `sub` | string | 行业细分标签（如「能源油气」「四大·寒假实习」） |
| `channel` | enum | `job` 校招 · `intern` 实习 · `exam` 招考 |
| `majorGroup` | enum | 板块 key，对应 `majors.json` 的 `groups` 键：`marine` 海洋·水产·食品 · `tech` 机械装备/船舶海工 · `elec` 电子通信计算机 · `energy` 能源电力/环境 · `civ` 建筑土木交通 · `bio` 生物医药化工 · `finance` 经济金融/会计管理 · `trade` 经贸物流外语 · `gov` 法学公共管理 · `media` 传媒艺术教育 · `general` 通用 |
| `nature` | enum | 企业性质：`soe` 央企/国企 · `private` 民企 · `foreign` 外企 · `public` 编制/公共部门 |
| `region` | enum | 主要工作地：`zj` 湛江 · `gz` 广州 · `sz` 深圳 · `fs` 佛山 · `dg` 东莞 · `zh` 珠海 · `gd` 广东其他 · `cn` 全国 |
| `city` | string | 展示用城市文本（如 `天津/湛江/深圳/上海`、`全国`） |
| `grades` | string[] | 面向届别，元素为 `"2027"` / `"2028"` |
| `majors` | string[] | 对口专业名（可含宽泛词如 `机械`、`化工`） |
| `window` | string | 招聘窗口的人话描述（如 `秋招 9-11 月`、`公告 10 月中 / 笔试 11 月底`） |
| `windowEnd` | int | 窗口结束月份，`0` = 常年或未定；用于过期判定 |
| `url` | string | 官网或招聘页地址（是否直达见 `jobLink`） |
| `note` | string | 行业备注：为什么适合广海学生、工作地点与强度、往年节奏等 |
| `tags` | string[] | 标签（如 `["央企","三桶油","海洋"]`），用于检索与展示 |
| `jobLink` | bool | `true` = `url` 直达官方招聘页；`false` = 企业官网首页 |
| `level` | string | **仅 `interns.json`**：难度 `入门` / `进阶` / `核心` |

**`jobLink: true` 的分布**：校招 176 条 + 实习 12 条 = 188 条。

---

## 2. 宣讲与公告（`events.json`）

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | 就业网原始 id（如 `jf59242`） |
| `title` | string | 活动 / 公告标题 |
| `date` | string | 日期 `YYYY-MM-DD`；公告类可能为空 |
| `time` | string | 时间段，如 `14:30-17:30` |
| `place` | string | 地点 |
| `kind` | enum | `宣讲会` · `招聘会` · `线上宣讲` · `招聘公告` |
| `mode` | string \| null | 举办形式，如 `现场招聘会`；多数为空 |
| `online` | bool | 是否线上 |
| `url` | string | 就业网原页面链接（只存链接，不转载正文） |
| `src` | string | 来源，如 `就业网` |
| `campus` | string | `湖光校区` / `海滨校区` / `阳江校区` / `线上`，可能为空 |
| `nature` | string | 企业性质（若原页给出） |
| `grades` | string[] | 面向届别 |
| `target` | string | 面向专业 / 学院（若原页给出） |

---

## 3. 专业体系（`majors.json`）

```jsonc
{
  "updated": "2026-12-10",
  "groups": { /* 板块 key → 展示信息 */ },
  "cats":   [ /* 62 个专业类 */ ],
  "broad":  [ /* 14 个大类（首页「按大类找」的入口） */ ]
}
```

- `cats[]`：`{ name, group, college, majors[] }` —— 专业类名、所属板块、对应学院、包含的本科专业；
- `broad[]`：`{ key, name, group, hint, cats[], majors[] }` —— 大类 key、名称、一句话提示、包含的专业类与专业；
- `groups`：11 个内容板块的展示配置（名称、顺序、颜色等，由前端读取）。

**层级**：`14 个大类 (broad)` → `62 个专业类 (cats)` → `253 个本科专业 (majors)`。

---

## 4. 元数据（`meta.json`）

```json
{ "version": 47, "updated": "2026-12-31T16:10:00", "counts": { "jobs": 875, "interns": 61, "exams": 12, "events": 86 } }
```

- `version`：与页面资源 `?v=N` 同步，每次 `update.py` 加一；
- `counts`：各文件 `items` 的长度。**注意**：`update.py` 旧版直接对整份 JSON 取 `len()`，数的是信封顶层键（实际写出来是 4/4/4/5），已于 v1.1.0 修正为取 `items` 长度；本仓库 2026-12-31 之前自动提交里的 `counts` 都是错的，改完这一版后下一轮自动更新会写回正确值。

---

## 5. 口径与约定

| 约定 | 规则 |
|---|---|
| 公司去重 | 取规范化名称：去括号内容、去「集团 / 股份 / 有限公司」等后缀后比对 |
| 过期判定 | 采集时点已过 `windowEnd` 对应月末即视为过季；`windowEnd = 0` 永不过季 |
| `updated` | 该文件内容最后一次生成日期；报告页另标「统计口径」日期 |
| 活动清理 | `events.json` 只保留在期活动，过期项由流水线自动剔除（所以条数会随日期减少） |
| 空值 | 统一用 `""`（字符串）或 `null`（有语义的空），不用 `"无"` 之类占位文本 |
| 不收录 | 任何个人联系方式、简历、内推码；只收公开岗位信息与外链 |

## 6. 新增字段的流程

1. 在对应 `tools/` 脚本（`build_data.py` / `data_*.py` / `gen/*.json`）里写入字段；
2. 同步更新本文件；
3. 跑 `python tools/update.py --fast` 重新生成 JSON 与 `report.html`；
4. 确认前端不报错后提交 PR。
