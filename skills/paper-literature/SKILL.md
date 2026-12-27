---
name: paper-literature
license: MIT
description: >
  科研先行工作检索、创新性排查、逐定理或逐主张全文比对、跨学科术语检索、追溯反例所针对的原始断言及引文支持核查。Use for prior-art mapping and novelty assessment across journals, preprints and classical sources. Pure bibliographic metadata lookup or single-paper summaries can use general search tools.
---

# Paper Literature v1.0.0

先明确要比较的具体命题。默认中文汇报，保留原文术语、数学符号、版本和可回查位置。以用户规定的检索范围、截止时间和访问边界为准。

## 选取深度

- **单条引文核查**：只核对引用版本、所在句、原文位置、相邻限定和支持程度；只读用户指定材料时不擅自扩展外检。
- **系统查新与先例比对**：按 [references/search.md](references/search.md) 执行。使用当前环境可用的学术数据库、网页和已授权本地全文，如实记录实际访问的渠道与日期；工具或全文不可得时调整渠道并写清缺口，不把计划查询列为已执行。
- **不依刊物声望排除先例**：除非用户明确限定，不按影响因子、期刊家族或年份忽略先行工作。查新不自动调用写稿或修改科学账本。

## 执行步骤

1. **拆分主张**：将声称的贡献拆成对象、假设、结论、量词、证据强度、已知基线与新步骤；用 `C1` 等稳定编号区分存在性、普遍性、方法与实现，并写明什么样的前人结果会消除该子主张的新意。
2. **先找最强冲突**：优先检索最可能推翻首创说法的工作，再沿定义、被引原文、相邻学科术语、经典文献与反向引用扩展。核实同一工作的预印本、期刊版与勘误，按实际可得全文和具体定理比对——不因题名相似认定重复，也不因记号不同认定创新。
3. **逐项比对逻辑关系**：写清出处、阅读深度、假设差异、结论包含方向和剩余贡献。把原作者的明确陈述与自己的推导分开；把“原文并无此断言”与“原文断言被反例推翻”分开；最接近来源仅见摘要时保持待核（`UNRESOLVED`），继续核查其他可得全文。
4. **交付结构化判断**：报告最强冲突与可保留的新意，将结论严格限定到已核范围。列出检索日期、有效查询、未覆盖范围和下一项判别证据，不从零命中推出“全球首次”。批量任务可用 `python -I <skill-dir>/scripts/audit_matrix.py matrix.csv --claims C1 C2`（`<skill-dir>` 为本 `SKILL.md` 所在目录，见 [scripts/audit_matrix.py](scripts/audit_matrix.py)）检查 CSV 证据矩阵完整性；脚本只核对记录规范，不判断定理真假或新颖性。

## Scope and permissions

Follow the user's requested scope and the host's access rules. For unpublished manuscripts, extract only minimal generic search terms—never upload private drafts, internal ledgers or sensitive data. Do not modify bibliographies, manuscripts or contact external services without explicit authorization. Never bypass paywalls or access controls, and never report an unperformed search or unread source as checked.
