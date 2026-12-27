# 参与贡献

感谢愿意改进一页简历 OnePage Resume。提交 Issue 或 Pull Request 前，请先看下面的约定。

## 本地验证

```bash
# 1. 核心单元测试（无依赖，Node 18+）
npm test

# 2. 可选：浏览器端到端测试
pip install playwright
python -m playwright install chromium
npm run test:e2e   # 等价于 python3 tests/e2e.py

# 3. 可选：重新生成 README 截图
npm run screenshots
```

提交前也可以先看一下 `.github/ISSUE_TEMPLATE/` 和 `.github/PULL_REQUEST_TEMPLATE.md` 里的约定。

## 必须遵守的设计约束

1. **单文件交付**：`index.html` 必须继续作为独立、可直接打开的单文件应用存在。CSS 与 JavaScript 保持内联，不引入构建步骤、运行时依赖或外部 CDN 资源。
2. **离线与隐私**：不添加任何网络请求、远程字体、远程图片、统计脚本、广告或上传逻辑；不要放宽 `<meta http-equiv="Content-Security-Policy">`。
3. **核心逻辑纯函数化**：示例数据、文档归一化 / 校验、安全链接过滤、联系人构建、文件名清洗、分页算法等放在 `CORE:START` / `CORE:END` 之间，通过 `globalThis.OnePageCore` 暴露，不访问 DOM；每个行为变化都在 `tests/core.test.mjs` 中补充用例。
4. **分页必须真实**：A4 尺寸保持 210×297 mm、页边距 14 mm × 15 mm、版心 180×269 mm；`.paper-page`、隐藏测量容器 `#measureHost` 与打印样式必须共用同一套 `.resume` 样式。章节标题不能孤零零留在页底。
5. **打印必须干净**：打印时只输出 A4 简历页面，不带工具栏、编辑区、页眉页脚或水印；`@media print` 中必须保留 `color-scheme: light` 与白色画布，否则深色 `<meta name="color-scheme">` 会让 PDF 页边距变成深灰。
6. **文案与界面**：界面使用简体中文；保持深蓝排版工作台 + 钴蓝 / 橙色 + 白色 A4 校样的视觉风格，不引入“AI 渐变”或千篇一律的圆角卡片。
7. **错误可理解**：导入失败、超大 JSON、无法解码的照片、单条内容超页等都要用人话说明原因和下一步怎么做，不直接抛出堆栈。

## 提交 Pull Request

- 从 `main` 拉分支，保持一次 PR 只做一件事。
- 说明动机、用户可见的变化和验证方式；界面改动请附上桌面与移动端截图。
- 确认 `npm test` 和 `python3 tests/e2e.py` 均通过（后者如果本地装了 Playwright）。
- 改动模板或排版时，请用 `page.pdf()` 检查导出 PDF 的页数与预览一致，并渲染确认没有裁切或深色页边。
- 新增功能请在 README 的功能表 / 使用指南中同步说明；已知限制也请如实写入。

## 报告问题

提 Issue 时请尽量附上：

- 浏览器与操作系统版本；
- 模板 / 强调色 / 疏密设置、大致内容量（或能复现的最小 JSON，注意隐去真实姓名、电话、邮箱、照片等个人信息）；
- 你期望的分页 / 打印效果与实际结果；
- 控制台是否有报错（F12 → Console）。