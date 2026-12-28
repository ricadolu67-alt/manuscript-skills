---
name: paper-verifier
description: >-
  核验科研主张、数学证明、数值与证书、物理公平性、跨文件复现和批量覆盖。也用于参考文献多源核对、DOI 错配、原文是否支持论断及定理适用性。Check scientific claims, run provenance, decimal bounds, bibliographic metadata and citation support. Excludes manuscript rewriting, novelty clearance and automatic ledger updates.
---

# Paper Verifier v1.1.0

先回答“哪一条具体结论，在什么前提下，有哪些依据”。核验范围由问题决定。有无账本均可用。单项核对不默认触发整篇科研流程。

## 操作边界

- “检查、解释、诊断”默认只读，可以独立手算、重推和核读已有记录。用户要求复算、复现、跑测试或执行含计算的任务时，先检查入口、读写路径、规模、依赖和副作用，隔离输出。只跑足以回答问题的步骤。不得重写原始数据、冻结检查点、旧基线或替作者批准。
- 账本核对遵循现有授权。沿用 `science-ledger` 的证据种类和检查状态双轴。作者与编辑角色的输入隔离持续有效，不通过切换技能绕过。变更科学主张另走获授权的 `science-ledger` 更新。核验自身不改稿或更新账本。
- 根据问题选择 [核验方法](references/methods.md) 的 `PROOF`、`NUMERICAL`、`CERTIFICATE`、`PHYSICAL`、`REPRODUCE`，可组合。图件导出与版式验收交给 `paper-figure`。
- 核对书目、DOI 或引用是否支持论断，按需读 [引文核验](references/citations.md) 的 `REFERENCE` 或 `CITATION_SUPPORT`。只查局部推导时无需扩展到外部文献。
- 多文件依赖、批量验收或复现范围问题，读 [批量覆盖](references/batch.md)。从独立约定确定预期集合，核对实际版本、唯一键、缺项与多项。逐项结果、覆盖程度和证据来源分开判断。未给全集时报告已核数量和覆盖未知。

## 从主张追到依据

原页转写存疑、给出自己的替代推导、跨文件核数或展示精度影响结论时，按需读 [原页与口径核验](references/source-check.md)。同一符号先核定义，关键公式回看可见原页。将文献身份、原文支持、当前适用性与数据可复现性分开。必要时用 [check_bounds.py](scripts/check_bounds.py) 判断闭区间与舍入值能否证明严格界。已能直接判断的单项不建表。

1. 标识主张与版本、公式或脚本位置，写明量词、单位、允许范围、证据类型和原验收标准。记录必要条件及哪些只是佐证。先查存在的替代证明或验证路径。
2. 沿关键依赖逆查源数据和真正执行的分支。以能区分竞争解释的最小检查开始。复用已有结果时标注来源与差异。确认执行逻辑、终止条件、模型和离散参数再比数值。
3. 必要时用 [compare_values.py](scripts/compare_values.py) 核对十进制结果。全量比对用 `--summary --require-complete` 并提供独立 `expected_ids` 或等效核对。逐项保留参考、实测、偏差、容差和算符。禁止事后调容差、只报平均误差或把展示精度默认为验收门槛。失败时检查输入与配置是否可比，再定位代码、理论或记录差异。条件冲突保留原结果，继续能独立完成的检查。
4. 对失败做影响分析。必要前提失效时指出需暂停、改窄或条件化的具体主张。非决定性测试失败不自动推翻独立证明。指出已充分支持却被写弱的结论。没有新增信息收益时停下，说明下一步必须获得的证据。

## 报告

先给最强受支持的结论及边界。跨文件冲突列出两处定位、采用哪一版及理由。涉及引文时分别说明身份、原文支持与当前适用性。按需列检查编号、依赖主张、来源位置、方法或命令、标准、测量、状态和影响。每一项只对所做检查标记 `PASS`、`FAIL`、`INCONCLUSIVE`、`NOT_CHECKED`、`UNAVAILABLE` 或 `NOT_APPLICABLE`。未运行用 `NOT_CHECKED`，缺输入用 `UNAVAILABLE`，做了仍无定论用 `INCONCLUSIVE`。分别交代源码检查、已有日志、局部复算、完整回放、独立实现和独立验收。进程成功、清单散列一致、同一代码再跑都不能自动证明科学结论。
