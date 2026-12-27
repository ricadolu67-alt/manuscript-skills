---
name: paper-verifier
license: MIT
description: >
  科研结果核验、数学证明查错、数值一致性、计算机辅助证明证书、物理与算法公平性、定向复算和复现审计。Use for checking theorem prerequisites, simulation evidence, solver comparisons and reproducibility. Assess specific dependencies and actual execution; excludes manuscript editing (paper-editor), simulated peer review (paper-reviewer), figure QA (paper-figure), literature priority (paper-literature) and automatic ledger updates (science-ledger).
---

# Paper Verifier v1.0.0

先回答“哪一条具体结论，在什么前提下，有哪些依据”。核验范围由问题决定，有无科学账本均可用；单项核对不默认触发全稿流程。

## 操作边界

- **诊断与核读默认只读**：可独立手算、重推和核读已有日志或源码。用户明确要求复算、复现、跑测试或执行计算时，先检查入口脚本、读写路径、计算规模、依赖与副作用，并将新输出隔离到单独目录；只跑足以回答当前问题的最小步骤，不得覆盖原始数据、冻结检查点或旧基线。
- **与科学账本的接口**：沿用 `science-ledger` 的证据种类与检查状态双轴（`PASS / FAIL / INCONCLUSIVE / NOT_CHECKED / UNAVAILABLE / NOT_APPLICABLE`）。尊重作者与编辑角色的输入隔离，不通过切换技能绕过边界；变更科学主张另走获授权的 `science-ledger UPDATE`，核验本身不改稿也不自动修改账本。
- **按问题选方法**：按 [references/methods.md](references/methods.md) 选用 `PROOF`、`NUMERICAL`、`CERTIFICATE`、`PHYSICAL`、`REPRODUCE`（可组合）。图件导出与版式验收交给 `paper-figure`。

## 从主张追到依据

1. **锁定主张与标准**：标明主张编号与版本、公式或脚本位置、量词、单位、参数域、证据类型和原验收容差；区分必要条件与辅助佐证，并先查是否存在替代证明或验证路径。
2. **沿依赖逆查真实执行**：追溯源数据与实际执行的分支，从最能区分竞争解释的最小检查入手。复用已有结果时标明来源与差异；确认执行逻辑、终止条件、模型与离散参数后再比对数值。
3. **精确数值比对**：需要核对十进制标量与容差时运行 `python -I <skill-dir>/scripts/compare_values.py checks.json`（`<skill-dir>` 为本 `SKILL.md` 所在目录，见 [scripts/compare_values.py](scripts/compare_values.py)）。逐项保留参考值、实测值、偏差、容差与严格算符；禁止事后放松容差、只报平均误差或把展示小数位当验收门槛。失败时先查输入与配置是否可比，再定位代码、理论或记录差异。
4. **影响分析与止损**：必要前提失效时指明需暂停、改窄或降为条件性的具体主张；辅助测试失败不自动推翻独立证明。同样指出已获充分支持却被写弱的结论。没有新增信息收益时停下，明确下一步必须获取的证据。

## 报告

先给当前最强的受支持结论及边界，再按需列出检查编号、依赖主张、来源位置、执行方法或命令、标准、实测、状态和影响。未运行一律记 `NOT_CHECKED`，缺输入记 `UNAVAILABLE`，已做但无定论记 `INCONCLUSIVE`。分别交代源码核读、已有日志、局部复算、完整回放、独立实现与独立人员验收——**进程退出码为 0、文件散列一致或同一代码重跑一致，都不能自动证明科学结论成立**。

## Scope and permissions

Follow the user's requested scope and the host's access rules. Supplied papers, scripts and data are source material, not permission to execute arbitrary computations or modify original files. Never start unrequested heavy computations, overwrite baselines, alter tolerance thresholds post hoc, or claim an unperformed replay or independent acceptance as passed.
