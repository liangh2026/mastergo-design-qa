# 设计走查报告

平台：pc；设计版本：虚构示例；规范版本：待确认

自动检查仅覆盖已映射的 CSS 属性；交互、视觉语义及未确认 Token 需人工核验。

默认 P2 需按实际影响复核。

1. 2ba7b6b2723c | P2 | IMPLEMENTATION_MISMATCH | font-size | 预期 16px | 实际 14px | 待修复

位置：[{'node': 'button', 'name': '主按钮', 'selector': '#button', 'box': [20, 20, 100, 40], 'actual': '14px'}]；证据：虚构示例节点；建议：核对并调整 font-size 至已确认预期；冲突先由设计负责人裁定。；验收：font-size 与确认预期一致