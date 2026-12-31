# 贡献指南

先说清楚：这是一个**学生维护的信息导航站**，不是招聘平台。所有改动都要过一条底线——

> **只按事实改，不编数据、不接「买排名 / 删信息 / 刷数据」的需求。**

---

## 我能帮什么

| 类型 | 怎么做 | 要不要写代码 |
|---|---|---|
| 数据错了（公司名、城市、专业、届别、链接） | 开 Issue，用**数据纠错**模板，附上依据（官网链接/公告截图） | 不用 |
| 链接挂了 | Issue 里贴 URL + 页面提示 | 不用 |
| 想加企业/岗位 | Issue 里给官方招聘页 + 岗位/届别/专业 | 不用 |
| 新功能 / 改交互 | 先开 Issue 聊场景，达成一致再动手 | 要 |
| 修 bug、改样式 | 直接提 PR | 要 |

> ⚠️ 不要提交任何同学的个人信息、简历、手机号、学号。这个仓库不存这些。

---

## 本地开发

```bash
git clone https://github.com/3164587947-alt/haida-career.git
cd haida-career
python -m http.server 8780 --bind 127.0.0.1
# 浏览器打开 http://127.0.0.1:8780/
```

- 只需要 Python 3.9+，**没有 npm，没有构建步骤**；
- 改完 HTML/JS 看不到效果：`Ctrl + Shift + R` 强刷（首页注册了 Service Worker）；
- 改数据后想看看报告页会不会算错：`python tools/build_report.py`。

## 改数据

- 批量/结构化的数据整理脚本放 `tools/`，生成结果写 `data/*.json`；
- 手工补一条企业，优先改 `tools/gen/*.json` 或对应的 `tools/data_*.py`，再跑 `python tools/build_data.py` 重新生成，**不要只手改 `data/jobs.json`**（会被下一次流水线覆盖）；
- 字段含义看 [`docs/DATA.md`](docs/DATA.md)；新增字段请同步更新该文档。

## 提交规范

提交信息用 `<type>: <说明>`：

| type | 用在哪 |
|---|---|
| `feat` | 新功能 / 新页面 |
| `fix` | 修 bug |
| `data` | 数据更新（含每日自动更新） |
| `docs` | 文档、README、截图 |
| `chore` | 构建脚本、忽略规则、杂项 |

示例：`feat(browse): 支持按城市筛选` / `data: 补充春招批次 12 条` / `docs: 更新界面截图`

## PR 检查清单

- [ ] `python -m http.server` 本地打开，改动的页面正常、控制台无报错
- [ ] 没有提交 `shots/`、`ref/`、`_hero_src/`、`*.log`、`__pycache__/`
- [ ] 没有编造数据；新数据的来源写在 PR 描述里
- [ ] 没有引入 npm / 打包工具 / 第三方追踪脚本
- [ ] 改了 `data/` 的话，`python tools/build_report.py` 跑过、`report.html` 正常
- [ ] 没有改动与本 PR 无关的文件

## 红线（PR 会被直接关掉的情况）

- 收钱改排名、删客观信息、刷好评；
- 提交爬取到的个人隐私（手机号、简历、身份证等）；
- 把「校园合作」页改成收学生费用的模式；
- 引入广告 SDK / 追踪脚本。

## 联系

邮箱：<a3164587947@163.com>（标题加 `[haida-career]`）
