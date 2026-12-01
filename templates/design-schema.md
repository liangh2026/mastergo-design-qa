# 设计输入 JSON
顶层 platform 必须是单一字符串 pc 或 mobile，不接受数组或其他值；viewport 为 {width,height}；version 为设计版本；nodes 数组。每节点含 id、name、selector、confirmed（人工确认映射）、source（真实节点证据）、styles（CSS 属性名及已归一化 CSS 值）、可选 rootCause（经确认的共性根因）。不确定属性省略。设计值使用 CSS px、rgb(...) 等与 computed style 相同的格式；禁止将设备物理像素直接当 CSS px。示例见 examples/design.json。
规则文件 rules 数组：每条含 id、status=verified、source、selector、property、value；selector 必须与已确认节点匹配。可选 tolerance（仅数值 px）。规范值和适用场景需团队确认。原始 MCP 返回单独保留，不假设固定接口格式。
