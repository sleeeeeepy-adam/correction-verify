---
name: correction-verify
description: Verify a claimed revision across Markdown, plain text and Word files, including stale values, expected counts and dependent calculations. 用于修改落地、旧值残留、派生值和跨文件同步核查。
---

# 修改结果一致性检查

1. 从用户原要求和旧版差异建立变更表。列出源字段、原值、目标值、单位、应出现的文件与位置、允许保留的历史位置、派生公式和取整规则。追踪摘要、表格、图注、附件、索引和导出版本。不要只依赖修改者给的文件列表。
2. 参照 [规则说明](references/rules.md) 建立 UTF-8 JSON。尽量为每个语义位置单列规则。先在旧版或人工制造的漏改样本上确认规则会失败，再检查最终版。只读取明确列出的文件。
3. 从这份 `SKILL.md` 所在目录运行 `python -B scripts/check.py examples/changes.json`。检查真实文件时，换成实际清单路径。回到错误位置确认哪些是历史值、引用或误报。记录允许保留的理由。另做一次不限制上下文的旧值全文搜索，逐条归类未被规则覆盖的位置。
4. 从可信原始输入独立复算派生结果，检查单位、分母、舍入、方向、结论和排名。核对图像、图表及 Word 渲染效果。脚本无法判定语义、版面或自动发现缺失文件。
5. 修复原始内容后重新导出，重跑全部受影响规则并记录文件指纹。只有授权修改时才改文件。交付逐项列出原问题、命中位置、例外、未覆盖范围、复算证据与结论。
