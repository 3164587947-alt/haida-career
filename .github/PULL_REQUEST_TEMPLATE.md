## 这个 PR 做了什么

<!-- 一句话说清；如果是改数据，写清改了哪几条、依据是什么 -->

## 类型

- [ ] `feat` 新功能
- [ ] `fix` 修 bug
- [ ] `data` 数据更新 / 纠错
- [ ] `docs` 文档 / 截图
- [ ] `chore` 杂项

## 自查

- [ ] 本地 `python -m http.server 8780` 打开过改动的页面，控制台无报错
- [ ] 没有提交 `shots/`、`ref/`、`_hero_src/`、`*.log`、`__pycache__/`
- [ ] 没有引入 npm / 打包工具 / 第三方追踪
- [ ] 新数据的来源已写在上面，没有编造
- [ ] 改了 `data/` 时跑过 `python tools/build_report.py`，`report.html` 正常
- [ ] 改了字段时同步更新了 `docs/DATA.md`
