# 科学账本格式 v0.2｜各模块之间的唯一科学接口

`science-ledger` 写账本，`paper-author` 与 `paper-figure` 读对外层产出正文与图件，`paper-editor`（含复核）读正文与账本。完整账本分两份文件；局部更新复用已有文件，只改受影响内容。输入权限如下：

| 文件 | 谁写 | 谁读 | 内容 |
|---|---|---|---|
| `LEDGER_PUBLIC.md` | 科学家 | 作者、制图、编辑、复核 | 论文可以说什么、必须带什么条件、不能说什么 |
| `LEDGER_INTERNAL.md`（+ `checks.csv`） | 科学家 | 科学核验；`paper-editor` 仅按 `CHECK` 权限读 I7 摘录 | 读过什么、查过什么、疑点、核验状态、改窄记录、评审遗留项 |

作者**不读**内部层。内部日志不进入正文；但已发现且影响主张的关键缺口必须反映到公开条件、断言强度或可消费范围，不能因隔离而隐去。

## 一、LEDGER_PUBLIC.md

### P0 头部

`project`、`ledger_version`、`source_versions`（推导/代码/数据/稿件版本或哈希）、`date`。

### P1 核心贡献

- `core_contribution`：一句可证伪的话。
- `reader_change`：读完后同行哪项判断会改变（一句）。

### P2 共享设定（全文只需交代一次）

每条一个 ID（`S1, S2, …`）：模型、算子/预言机、假设、记号约定、全局计账边界。作者在 Setting/Methods 写一次，结论处可引用 ID，不重复。

`S#` 中属于**计账约定**的条目（例如“匹配”在什么意义下成立）标 `accounting: yes`。这类条目帮助作者把握分寸，正文通常只需在第一次用到时用一句自然的话交代，不必升格为正式定义并在每个结论处引用。

### P3 主张

每条主张一个块：

| 字段 | 含义 |
|---|---|
| `id` | `C1, C2, …`，跨版本稳定 |
| `role` | `DECISIVE`（支撑核心贡献）/ `SUPPORTING` / `EXTENSION` / `CLASSICAL`（已有结果，引用不认领） |
| `statement` | **最强成立版本**：量词、参数域、比较对象、结论阶都写清 |
| `basis` | `THEOREM / CONDITIONAL_DERIVATION / ASYMPTOTIC / NUMERICAL / MEASUREMENT / ASSOCIATION / HYPOTHESIS / CONJECTURE` |
| `assertion` | 正文可用的断言强度：`ESTABLISHED`（prove/show/establish）· `CONDITIONAL`（在明示且未证的前提下）· `NUMERICAL`（在所测范围内）· `CONJECTURED`（猜想/候选） |
| `truth_conditions` | 去掉就会使 statement 变假的条件；或引用 `S#`。作者把它们完整放进定理/命题陈述（或模型一节），正文只作自然指代，不逐条搬进摘要和引言 |
| `reader_condition` | 摘要或引言省略后会使同行误解结论的必要条件；确无必要时写 `none`。保留实际需要的数量，可合并共同设定或有依据地拆分主张，不能因条数或篇幅上限删除条件。量词属于 `statement`；此字段不替代完整 `truth_conditions` |
| `evidence` | 可定位：定理号/附录/图/表/源文件§ |
| `prior_work` | 最接近先例 + 精确差异（一行） |
| `do_not_say` | 离它最近、但为假的更强说法（一行）。给作者一道明确的栅栏，而不是一团免责 |
| `rescope_note` | 可选：若是改窄后的版本，说明去掉了什么、为何不能回到原版（一行） |
| `plain_reading` | `DECISIVE` 必填：用同行读者的话一句说清它意味着什么，不带量词细节（细节在 `statement`） |
| `mechanism` | `DECISIVE` 必填：简述证明的关键一步，或说明一个变化如何影响所观察的现象。用已有依据补出读者容易漏掉的那一步，保留它成立的条件；证据只提示一种解释时就说到这里，原因未明可直说 |
| `surprise` | 可选：这条结论哪里违反直觉、或推翻了什么常见预期（一句） |
| `story_role` | `setup` / `payoff` / `aside`，帮助作者组织叙事；不规定摘要必须从某种角色开始，也不替代科学重要性判断 |

**语言：** 对外层中作者会读的字段——`core_contribution`、`reader_change`、`S#`、`statement`、`truth_conditions`、`plain_reading`、`mechanism`、`surprise`、`prior_work`、`do_not_say`、P4、P6——默认随目标稿件语言书写，语气是向同行讲述，不是审计记录；内部层与给用户的说明可用中文。

`plain_reading` 与 `mechanism` 是给作者讲故事的原料，不是新的科学断言：它们不得比 `statement` 更强，读起来更直白不等于范围更宽。

**`assertion` 的判定**见 [proof_and_claim_status.md](proof_and_claim_status.md)：有充分依据的结论不因尚缺额外独立复核而自动降级；但“文件中写有证明、尚无人反驳”本身不证明正确性或必要前提。未读证明及实质未决项须如实记录，不能据此升级为 `ESTABLISHED`。证据仅为数值时用 `NUMERICAL`；依赖明示未证条件时用 `CONDITIONAL`。

### P4 推论与比较（防写弱）

由已有主张直接推出、值得写进论文且有证据支持的读法。比较阅读日志记入内部层 I6；若缺失先例影响改进或优先权主张，该主张须收窄或暂不纳入 P4，不能只把缺口转移到内部。例如：上下界在某参数区间匹配 ⇒ Θ；相对先例的改进或分离；一般情形已证却只写了特例。每条：`id (I1…)`、`statement`、`from`（由哪些 C 推出）、`regime`、`why_it_matters`（一行）。

### P5 主张关系（只写影响叙事顺序的）

`C_a REQUIRES C_b`（必须先讲 b）；`C_a CONTRASTS prior` 等。完整依赖图在内部层。

只写依赖与对照，不写重要性排序。范围限制写在该主张的 `do_not_say` 里，叙事组织参考 `story_role`。

### P6 开放问题

只列真正的科学开放问题（供 Discussion）。内部待办、未执行检查、包装问题**不在此列**。

### P7 证明单元（可选）

作者需要写附录证明时，账本可在此给出可公开使用的证明文本，按主张 ID 分节。只写数学，不写核验状态。

### 对外层的硬约束

1. 正文不得出现对外层没有的科学断言。
2. 整篇稿应覆盖保留的 `DECISIVE` 主张及 P4 推论；局部任务只处理相关部分。不能悄悄弱化或漏掉支撑当前贡献的结果。
3. `truth_conditions` 不得被编辑从定理/命题中删除；可合并措辞、可改为引用共享设定。摘要和引言里只保证 `reader_condition` 在场。
4. 对外层不写内部检查日志、核验状态枚举或免责模板；允许可定位证据引用。影响主张真假的已知缺口须在主张条件、强度或范围中体现。
5. 重复条件可在 P2 定义为 `S#` 并引用；各主张必须仍能明确识别其适用条件。不要为机械去重牺牲可读性或完整性。

结构与边界一致性可使用 `python -I scripts/ledger_check.py LEDGER_PUBLIC.md [--checks checks.csv]` 自动初检。

## 二、LEDGER_INTERNAL.md

| 节 | 内容 |
|---|---|
| I1 材料 | 实际读取的材料及阅读深度（标题/摘要/全文/逐式）；实际执行的计算；未读或不可得项 |
| I2 新颖性初筛 | 按 `templates/novelty_triage.md` |
| I3 检查记录 | `checks.csv`（字段见 `references/check_record_schema.md`），一行一条 claim–check |
| I4 依赖图 | 按 `references/claim_dependency_map.md` |
| I5 改窄与升级日志 | 每条失败或被质疑的主张：原表述 → 失败点 → 尝试过的成立范围 → 结局 `KEEP / RESCOPED / WEAKENED / WITHDRAWN` + 理由；以及防写弱扫描发现的 P4 推论来源 |
| I6 疑点 | 尚未裁决的内部疑虑；每条注明会不会改变某个 C 的真假（会 → 必须进 I3 成为检查项） |
| I7 评审遗留项 | 每条外部评审意见：来源、原文要点、处置 `ADOPTED / DECLINED(理由) / OPEN`、对账本的影响。局部任务检查相关未决项；整篇修订检查全部适用项 |
| I8 就绪度 | 科学轨 `gate_status`（`references/review_status_rules.md`）及最小解除条件 |

## 三、版本与交接

- 实质账本更新提升 `ledger_version` 并保留主张 ID；改窄或删除的主张在 I5 留痕。纯排版修订不强制新增科学版本。
- 作者交付正文时注明所依据的 `ledger_version`。
- 复核做双向检查：正文是否超出对外层（越界），以及 `DECISIVE` 主张与 P4 推论是否被写弱或漏写（不足）；同时检查 I7 中适用 `OPEN` 项是否仍未处理。
