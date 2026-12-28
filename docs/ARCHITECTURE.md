# 架构设计

这套工具的设计围绕五个具体问题展开：为什么把写作拆成独立角色、为什么做两层账本、上游核验与外审怎么接进主链、哪些检查交给代码、以及为什么同一套规则必须区分硬约束和参考提示。

## 1. 为什么分开核验和写作

如果把“查推导、写正文、画图、审稿”放在同一个对话里做，模型容易把核验阶段产生的疑虑带进正文——比如某条证明尚未做独立复核，正文里就会不自觉地把 `we prove` 写成 `may suggest`，或者在每段末尾追加一句 `this does not imply ...`。

因此，仓库用文件读写权限来切分角色，而不是只在提示词里口头要求“不要写防御性套话”：

| 分层 | 角色 | 写入 | 允许读取 | 禁止读取 |
|---|---|---|---|---|
| 专项上游 | `paper-literature` | 查新报告、可选证据矩阵 CSV | 待比对主张、通用检索词、已授权文献 | 未公开原稿全文（检索时）、无关私密记录 |
| 专项上游 | `paper-verifier` | 核验报告、隔离目录内的定向复算结果 | 待核主张、推导、代码、日志与原始数据 | 不绕过作者/编辑隔离，不覆写原始基线 |
| 核心 | `science-ledger` | `LEDGER_PUBLIC.md`、`LEDGER_INTERNAL.md`、`checks.csv` | 原材料、推导、数据、查新与核验结果、评审意见 | 无关私密材料 |
| 核心 | `paper-author` | 稿件、图简报、按需 `TALK_NOTE.md` / `EDITOR_HANDOFF.md` | `LEDGER_PUBLIC.md`、现稿、图件、自有范文 | `LEDGER_INTERNAL.md`、`checks.csv`、核验日志 |
| 核心 | `paper-figure` | 绘图脚本、PDF/SVG/PNG 图件、验收记录 | `LEDGER_PUBLIC.md` 相关条目、图简报、真实脚本与数据 | `LEDGER_INTERNAL.md`、原始审稿日志 |
| 核心 | `paper-editor` | 编辑稿、`EDIT_NOTES.md`、`CHECK_REPORT.md` | 当前稿、同版 `LEDGER_PUBLIC.md`、I7 单独摘录、交接摘录 | 完整 `LEDGER_INTERNAL.md`、完整作者笔记 |
| 专项下游 | `paper-reviewer` | 模拟外审报告（默认只读） | 审稿人可见的主文、图件、补材与公开入口 | 严格盲审时不读 `LEDGER_INTERNAL.md` 与内部日志 |

`LEDGER_PUBLIC.md` 是写稿、制图与编辑之间唯一的科学事实接口。上游的 `paper-literature` 与 `paper-verifier` 把深度查新与深度验证外包出来，避免 `science-ledger` 变得臃肿；下游的 `paper-reviewer` 脱离内部账本做外部读者视角的压力测试，发现的问题可回流进 `science-ledger` 的 `I7`。

## 2. 两层账本：把“核验进度”与“正文强度”拆开

`science-ledger` 产出两层文件：

- **对外层（`LEDGER_PUBLIC.md`）** 只放读者和作者需要知道的科学内容：共享设定 `S#`、主张 `C#` 的最强成立版本、决定真假的 `truth_conditions`、摘要和引言必须保留的 `reader_condition`、不能据此得出的结论 `do_not_say`，以及用于解释结果及其机制的 `plain_reading` / `mechanism` 和防写弱推论 `P4`。
- **内部层（`LEDGER_INTERNAL.md` + `checks.csv`）** 放阅读深度、检查记录、依赖图、改窄历史、未决疑点 `I6`、审稿遗留项 `I7` 和科学关口 `gate_status`。

已有充分依据的结论，不因尚缺额外独立复核而自动降级。独立复核的完成情况记录在内部账本中，是否影响审查结论取决于该项检查的必要性；反之，已经发现且影响真假的实质缺口，必须通过改窄、降为 `CONDITIONAL` 或暂缓使用反映到对外层，不能借隔离藏在内部。

为了降低已有草稿的冷启动门槛，`science-ledger` 支持 `BOOTSTRAP` 模式：直接从现有 `.tex` 的摘要、定理、公式与图注反推出初版 `LEDGER_PUBLIC.md`，不必一开始就填完整张 `checks.csv`。

## 3. 确定性脚本与 LLM 的分工

大模型适合处理依赖语境的判断（论证顺序、段落推进、物理直觉解释、文献逻辑蕴含），但在机械核对上很不稳定。仓库把五类可程序化验证的检查拆到了独立脚本里：

```mermaid
flowchart TB
    subgraph L0["1. 查新与数值核验层"]
        MAT["matrix.csv + readings.csv"] --> AM["audit_matrix.py<br/>强制直接阅读证据 / 阅读清单版本核对"]
        VAL["checks.json / bounds.json"] --> CV["compare_values.py + check_bounds.py<br/>精确有理数容差与保守区间严格界核验"]
    end

    subgraph L1["2. 账本层"]
        LP["LEDGER_PUBLIC.md + checks.csv"] --> LC["ledger_check.py<br/>防泄密 / 字段闭合 / 重复表头 / 关口聚合"]
    end

    subgraph L2["3. 文稿层"]
        TEX["MAIN.tex + SUPP.tex"] --> PD["prose_diag.py<br/>符号重定义 / 语态混用 / 悬垂分词 / 跨文档错号"]
    end

    subgraph L3["4. 图件层"]
        PLT["Matplotlib 绘图脚本"] --> PS["physstyle.py + ps.lint<br/>精确栏宽 / 闭合边框 / 配色与图内文字检查"]
        PS --> OUT["PDF / SVG / PNG"]
        OUT --> CD["check_delivery.py<br/>尺寸 / 嵌入字体 / 最小字号 / DPI / SHA-256"]
    end

    L0 --> L1
    L1 --> L2
    L1 --> L3
```

分工原则是：**脚本负责抓出确定性异常并给出位置，模型负责结合上下文决定怎么改，最终科学判断与高倍率目检仍由人负责。**

## 4. 分层约束与跨模型适配

按个人使用经验，同一套写作规则在不同模型上的表现差异较大：

- 偏重叙事流畅度的模型（如 Claude、Gemini 系列）对反面示例和双读者视角反馈较好；
- 合规性与防御性较强的模型（如部分 Codex / GPT 版本）面对密集的数字上限和强制交接清单时，容易把精力消耗在逐条打勾和追加免责上，反而把段落写僵。

为了避免规则本身破坏可读性，写作和编辑规范拆成三层：

1. **Tier A（科学保真，硬约束）**：断言强度、量词、参数域、`truth_conditions`、`reader_condition`、一符一义、文献归属不得出错。
2. **Tier B（去防御与无工作流痕迹，硬约束）**：不打印内部状态、文件名、空洞优先权免责或 `do_not_say` 原句。
3. **Tier C（启发式诊断，非绑定）**：分号密度、图注字数、浮动体距离、`prose_diag.py` 数值、默认开场顺序都只是复读提示，绝不单独作为 `FIX` 理由。

同时，所有技能按任务范围裁剪工作量：局部改一小节不需要重跑全稿提纲、开场对比或全套辅助文档。

## 5. 什么时候需要返工

`paper-editor` 的 `CHECK` 结论按严重度排序：

```text
RETURN_TO_LEDGER  >  RETURN_TO_AUTHOR  >  FIX  >  PASS
```

- 科学缺口或未核实的新主张退回 `science-ledger`（必要时先经 `paper-verifier` 或 `paper-literature` 核查）；
- 缺少主线论证或整段叙事缺口退回 `paper-author`；
- 局部措辞、符号重名、硬编码编号或遗漏条件在 `paper-editor` 内直接 `FIX`；
- 编译、字体或工具链问题单列在 `Environment:` 一行，不覆盖内容判定。

每轮返工只重查受影响的部分，默认最多两轮完整往返；如果仍未收敛，直接把剩余问题交给作者本人裁决。

## 6. 仓库目录结构

```text
manuscript-skills/
├── skills/
│   ├── science-ledger/     # [核心] 两层账本规范、模板与 ledger_check.py
│   ├── paper-author/       # [核心] 起草规范、稿型/章节片段、BYO 范文说明与 prose_diag.py
│   ├── paper-figure/       # [核心] 制图设计/验收规范、期刊预设、physstyle.py 与 check_delivery.py
│   ├── paper-editor/       # [核心] 编辑/去 AI 味/双向保真规范与同步版 prose_diag.py
│   ├── paper-literature/   # [专项] 查新检索规范、阅读清单与 audit_matrix.py
│   ├── paper-verifier/     # [专项] 证明/数值/区间/引文/批量核验规范、compare_values.py 与 check_bounds.py
│   └── paper-reviewer/     # [专项] 学科模拟外审标准、数学自检与独立复审规范
├── examples/
│   └── heat_demo/          # 可直接运行的教学样例（覆盖全部脚本）
├── scripts/
│   └── validate.py         # 静态包结构、双份同步、脱敏与 MANIFEST.sha256 校验器
├── tests/                  # 覆盖 7 个模块配套脚本与包校验的单元测试
└── docs/                   # 架构说明、使用指南与实验依据（EVALUATION.md）
```

`paper-author` 与 `paper-editor` 共享的参考文档和 `prose_diag.py` 保留两份副本，是为了让每个 skill 目录都能独立复制到宿主工具中使用；两份文件的一致性由 `scripts/validate.py` 和 GitHub Actions 自动校验。
