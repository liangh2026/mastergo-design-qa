# MasterGo 设计走查 Skill

用于比较 MasterGo 设计、团队 Token 和开发页面，并输出中文走查报告。

## 单端执行约束
每次任务只能选择 `pc` 或 `mobile`，不提供合并走查选项。若需检查另一端，创建新任务并使用独立输出目录。

## 安装与使用

解压后将整个 `mastergo-design-qa` 文件夹复制到 Codex 的技能目录（通常为 `~/.codex/skills/`）。如列表未刷新，重新打开 Codex。读取设计需要连接 MasterGo MCP，浏览器取证取决于当前环境提供的工具。

调用示例：使用 MasterGo 设计走查 Skill，检查我选中的移动端设计与开发预览，记录视口、实现偏差和复验条件。

`SKILL.md` 是入口。`rules/` 保存两端 Token，`references/` 保存证据规则，`checklists/` 保存检查清单，`templates/` 和 `examples/` 提供报告与示例，`assets/tokens/` 保留原始规范图。

PC 已记录画布展示的间距、字号与行高、字重标注。移动端已记录部分 Decorator 名称。两端精确语义和值的验证状态见各自注册表。包内提供走查流程和 Markdown 报告模板，实际取证依赖当前连接的工具。

## V1.3 Codex / WorkBuddy 适配（候选版）
- Codex / WorkBuddy：见 adapters 对应说明；MCP 配置示例需按客户端实际版本验证。
- 安装依赖：`npm install`、`npx playwright install chromium`、`python -m pip install -r requirements.txt`。
- URL：`node scripts/capture.mjs https://example.test design.json capture url`。
- CDP：先由用户配置专用本地调试浏览器并登录，设置 `QA_CDP_ENDPOINT=http://127.0.0.1:9222`，再执行 `node scripts/capture.mjs https://example.test design.json capture cdp`。目标 URL 必须唯一匹配已打开标签页，视口须一致。
- MHTML（实验）：`node scripts/capture.mjs page.mhtml design.json capture mhtml`；先与原始截图人工确认还原效果，不能验证动态交互。
- 比对：`python scripts/review.py design.json capture/actual.json rules/pc-tokens.json report`（移动端换 mobile）。JSON 规则暂未将 YAML 展示标签当作正式语义 Token。
- 看板：走查报告必须同时输出自包含 HTML 看板：`python scripts/dashboard.py report/report.json 实现截图 设计稿截图 走查看板.html --marks marks.json --subtitle "PC 端 · 采集模式 · 日期"`。看板样式模板为 `templates/review-dashboard.html`（内嵌截图、标注、统计卡片、差异清单），2026-11-30 起为标准报告样式。
- 测试：`python -m unittest discover -s tests -v`、`node --test tests/capture.test.mjs`。
- 真实 WorkBuddy、MasterGo MCP、内网/CDP/MHTML 浏览器端到端验证尚未执行；本版不作为正式发布版。
