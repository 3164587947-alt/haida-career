# 更新日志

本项目的所有重要变更都会记在这里。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

## [1.1.0] - 2026-12-31

### 新增

- `docs/screenshots/`：封面图与 7 张 1280 宽界面截图（首页 / 岗位浏览 / 宣讲日历 / 数据观察 / 对口清单 / 校园合作 / 关于）
- `docs/DATA.md`：数据字典（`jobs / interns / exams / events / majors / meta` 字段说明、枚举值与口径）
- `LICENSE`（代码 MIT + 数据文档 CC BY-NC 4.0）、`CONTRIBUTING.md`、本文件
- `.github/workflows/update.yml`：每天北京时间 06:00 自动跑数据流水线并提交
- `.github/workflows/deploy-pages.yml`：push 到 `main` 后自动部署 GitHub Pages
- `.github/ISSUE_TEMPLATE/`（bug / 功能 / 数据纠错）与 `PULL_REQUEST_TEMPLATE.md`
- `data/meta.json`：修正计数（`counts` 此前被错误地写成顶层键数量 4/4/4/5，现为 875 / 61 / 12 / 86），版本号 v47

### 变更

- `README.md` 重写：封面图 + 界面预览表 + 架构图（Mermaid）+ 数据口径 + 路线图 + 合规红线
- `tools/update.py`：修正 `meta.json` 计数逻辑——数据文件是 `{channel, label, items:[...]}` 结构，原来直接 `len()` 数的是顶层键（恒为 5），改为数 `items`

### 修复

- 仓库此前未提交 `.github/`，README 里写的「Actions 已配置」与仓库实际不一致，本次补齐
- 合并远程 main 的 19 个自动更新提交（含已在线运行的 `update.yml` 与最新数据），页面版本号对齐到 `?v=47`；用最新数据重拍全部截图

## [1.0.0] - 2026-12-10

### 新增

- 首版上线：首页、岗位浏览、宣讲日历、数据观察、对口清单、校园合作、关于 7 个页面
- 数据：校招 875 / 实习 61 / 招考 12 / 宣讲与公告 107；专业映射 14 板块 · 62 类 · 253 专业
- 纯静态前端：`js/app.js`（筛选 / 日历 / 分享）、`js/share.js`、`js/track.js`
- PWA：`sw.js` + `manifest.webmanifest`
- 数据流水线 `tools/update.py`（抓取 → 链接探测 → 合并 → 报告）
