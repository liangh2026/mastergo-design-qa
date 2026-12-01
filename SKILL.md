---
name: mastergo-design-qa
description: 使用 MasterGo 设计稿、PC 与移动端团队 Token 和浏览器证据进行设计走查、响应式比对、实现偏差归因及修复复验。
---

# MasterGo 设计走查

1. **确认范围**：记录 MasterGo 文件、页面和节点 ID，开发地址、构建版本、端别、视口和状态。每次任务必须且只能选择 pc 或 mobile；不提供合并走查模式。端别不明确时先询问，禁止混用规范。每次使用独立采集与报告目录。
2. **读取设计**：通过已连接的 MasterGo MCP 获取目标节点和必要的子节点、组件、变量与样式引用。记录布局、尺寸、填充、描边、字体、间距、圆角、阴影和交互的原始属性及单位。按需读取父级约束。仅在工具需要选区且无法直接定位时请用户选中目标。
3. **核对规范**：读取对应端别的 `rules/*-tokens.yaml` 和 `references/`。已确认的画布文字用于核对对应标注。只有语义和适用范围明确的已验证值可作为精确判定依据。示例样式、色块和待校验项仅作参考。
4. **采集实现**：优先用 Playwright，在匹配的视口、内容、字体加载状态和交互状态下获取截图、DOM、计算样式、尺寸和操作结果。记录选择器、单位、时间和证据缺口。
5. **比对并报告**：按 `checklists/` 检查。每条问题引用两侧证据，记录差异、影响、修复建议和可观察的验收条件。证据能证明同一根因且同一修复可解决时合并，列出受影响实例。报告使用 `templates/review-report.md`，并**必须同时生成自包含 HTML 走查看板**：`python scripts/dashboard.py <report.json> <实现截图> <设计稿截图> <输出.html> --marks marks.json ...`（样式模板 `templates/review-dashboard.html`），看板内嵌两侧截图 base64、差异标注（红色虚线框+编号）、统计卡片、问题清单、待确认事项与抽样一致项，单文件可直接转发；标注坐标来自实现采集的元素 box 与设计稿节点坐标，同根因问题合并后编号。
6. **复验**：在相同目标、视口和状态下重新采集。记录时间、证据及 `PASS`、`FAIL`、`BLOCKED` 或 `NOT_RECHECKED`。

证据顺序依次为已批准的页面决定、MasterGo 结构化设计、已验证团队 Token、运行时 DOM/CSS、截图、UX 经验。来源冲突时同时列出证据。截图可支持视觉观察，精确隐藏属性需结构化证据。

- `DESIGN_SPEC_CONFLICT`：设计与适用的已确认规范冲突。
- `IMPLEMENTATION_MISMATCH`：实现与批准的设计或已验证的实现要求不符。
- `UX_RECOMMENDATION`：有观察依据的体验建议。
- `NEEDS_CONFIRMATION`：证据、适用范围或意图不足，列出需要确认的事项。

P0 为发布阻断，P1 为关键流程严重受影响，P2 为范围有限或存在绕行方案的问题，P3 为低影响细节。根据影响分级，并单独记录证据置信度。优先用中文输出，保留规则标识和原始属性。

引用入口：`references/common/`、`references/pc/README.md`、`references/mobile/README.md`。

## V1.3 Codex / WorkBuddy 执行
先识别 Codex / WorkBuddy，参照 adapters 对应安装说明。发现并实际调用 MCP，不假定工具名或返回字段。MasterGo 原始响应保存为 mcp-raw.json；按 templates/design-schema.md 映射已确认属性，未知字段不填；选择器需人工确认，每次仅执行已确认的单一端别。采集优先 URL，鉴权失败询问用户是否授权 CDP；再失败才建议离线 MHTML，不自动跨越安全边界。使用 scripts/capture.mjs 的 url/cdp/mhtml 模式；离线必须与原始截图核对后才能比对。运行 scripts/review.py 生成 HTML/JSON/Markdown。YAML 为规范原始记录，JSON 为执行规则；只有语义、适用选择器、精确值、来源均确认后才可加入 JSON verified rules。现有展示标签不自动升级。报告注明采集模式、证据缺口和未执行测试。不得发送敏感业务数据或登录态到未经批准的服务。
