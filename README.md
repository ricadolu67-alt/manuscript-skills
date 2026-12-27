# Manuscript Skills

一套用于英文科研论文写作、制图、核验与审稿自查的模块化 Agent Skills，附带五组 Python 静态检查脚本。

主要用来减少大模型处理论文时的常见问题：遗漏前提或过度保守、改稿后的符号冲突与图号错位、期刊图件版式不一致，以及查新和数值核对缺乏可回查依据。默认面向英文 LaTeX 论文，说明文档为中文，核心流程也可用于一般实验或工程稿件。

**不需要一次学完或装完全部模块。** 每个技能都可单独使用，建议按下面三种方式逐步上手。

## 按你手里的材料直接开始（冷启动）

不必一上来就从零建完整账本，按当前手头状态选一行即可：

| 你手里现在有什么 | 最省事的第一步 |
|---|---|
| 一篇写了一半或已写完的 `.tex` 草稿（无账本） | 先直接跑 `prose_diag.py` 或用 `paper-reviewer` 体检；准备精修时，用 `science-ledger` 的 `BOOTSTRAP` 模式从现稿逆向抽一版轻量 `LEDGER_PUBLIC.md` |
| 只有推导笔记、仿真代码和结果 | 用 `science-ledger` 理清核心贡献与成立条件；需要深度查错或复算时再配合 `paper-verifier` |
| 只想按期刊规范画图或验收现有图件 | 直接用 `paper-figure`（不要求先有账本） |
| 刚有想法或反例，不确定前人是否做过 | 直接用 `paper-literature` 做逐定理/逐主张先例比对 |
| 准备投稿或刚收到审稿意见 | 用 `paper-reviewer` 做模拟外审，或用 `science-ledger UPDATE` 逐条登记审稿意见 |

可直接复制的开场提示词见 [使用指南](docs/USAGE.md)。

## 模块分层

仓库分为**核心 4 件套**（日常写稿、画图与保真编辑）和**专项 3 件套**（深度查新、复算核验与模拟外审），通过 `LEDGER_PUBLIC.md` 衔接：

```mermaid
flowchart LR
    subgraph Pre["专项上游（按需）"]
        LIT["paper-literature<br/>查新与先例比对"]
        VER["paper-verifier<br/>证明 / 数值 / 复现核验"]
    end

    SL["science-ledger<br/>两层科学账本"]
    PA["paper-author<br/>起草与重构正文"]
    PF["paper-figure<br/>期刊制图与验收"]
    PE["paper-editor<br/>编辑与双向核查"]
    REV["paper-reviewer<br/>目标期刊模拟外审"]

    LIT --> SL
    VER --> SL
    SL -- "LEDGER_PUBLIC.md" --> PA
    SL -- "LEDGER_PUBLIC.md" --> PF
    PA --> PE
    PF --> PE
    PE --> REV
    REV -. "审稿意见入账" .-> SL
```

整体设计取舍、隔离边界与分层约束见 [架构设计](docs/ARCHITECTURE.md)。

### 核心 4 个技能（日常使用）

| 技能 | 版本 | 适用场景 | 不负责的内容 |
|---|---|---|---|
| `science-ledger` | v0.8.1 | 从现稿逆向起账（`BOOTSTRAP`）、新建/更新两层账本、判断科学就绪度 | 不写论文正文 |
| `paper-author` | v0.11 | 根据 `LEDGER_PUBLIC.md` 起草全稿、改写小节或重组论证结构 | 不读内部核验日志，不自行补充结果 |
| `paper-figure` | v1.0.0 | 按 JFM、PRL、ARMA、SPE Journal、WRR 等规范制作可复现图件并验收落版文件 | 不编造数据，不替代人工目检 |
| `paper-editor` | v0.11 | 改写稿件节奏、删减防御性套话、对照账本双向核查越界与漏写 | 不自行改动科学结论 |

### 专项 3 个技能（按需选用）

| 技能 | 版本 | 适用场景 | 不负责的内容 |
|---|---|---|---|
| `paper-literature` | v1.0.0 | 先行工作检索、逐定理逻辑蕴含比对（$A \Rightarrow B$ vs $C \Rightarrow D$）与引文支持核查 | 不改稿，不从零命中推出首创 |
| `paper-verifier` | v1.0.0 | 证明查错、精确十进制数值比对、计算机辅助证明证书与复现审计 | 不改稿，不自动更新账本 |
| `paper-reviewer` | v1.0.0 | 脱离内部日志的目标期刊模拟外审、证据反向核对与优先级排序 | 不代写审稿回复或改动原稿 |

### 配套检查脚本

模型适合推理与改写，但做计数、查符号冲突、精确数值比较和检查 PDF 字体嵌入并不稳定，这部分由 Python 脚本完成：

| 脚本 | 依赖 | 检查内容 |
|---|---|---|
| `skills/science-ledger/scripts/ledger_check.py` | 仅标准库 | 对外账本防泄密、字段与引用闭合、重复表头拦截、`checks.csv` 关口聚合 |
| `skills/paper-editor/scripts/prose_diag.py` | 仅标准库 | 递归读取 LaTeX（含 `\input` 与 `--supp`），提示符号重定义、同节语态混用、悬垂分词、硬编码图号、补充材料错号 |
| `skills/paper-figure/scripts/physstyle.py` + `journal_style.py` + `check_delivery.py` | 路由与 SVG 零依赖；画图/PDF/PNG 按需装 `matplotlib`、`pymupdf`、`pillow` | 期刊栏宽与字体路由、Matplotlib 画布 `ps.lint`、导出 PDF/SVG/PNG 尺寸、嵌入字体、字号与 DPI 核对 |
| `skills/paper-literature/scripts/audit_matrix.py` | 仅标准库 | 校验文献比对 CSV，拦截非全文/节级直接阅读却给出非 `UNRESOLVED` 结论的记录 |
| `skills/paper-verifier/scripts/compare_values.py` | 仅标准库 | 基于 `Decimal`/`Fraction` 的精确有理数标量容差核对（防浮点误差、防重复 JSON 键、防零参考缺 `atol`） |

## 示例

下面是一张由 [examples/heat_demo/plot_amplification.py](examples/heat_demo/plot_amplification.py) 生成的 JFM 风格教学示例图（134.96 mm 栏宽，通过 `ps.lint` 与 `check_delivery.py --strict` 检查，固定 `svg.hashsalt` 可逐字节复现）：

![1D heat-equation amplification factor rendered in JFM style](examples/heat_demo/fig_amplification.svg)

<details>
<summary>查看教学样例上的脚本检查输出</summary>

账本边界与关口检查（`ledger_check.py`）：

```text
== Ledger contract check: examples/heat_demo/LEDGER_PUBLIC.md
version=demo-1.0 | settings=2 | claims=3 (DECISIVE=2) | implications=1
contract_status: PASS
checks.csv rows=3 | computed_gate_status: PASS (scope-limited)
Scope: deterministic schema/isolation check only; contract PASS is not scientific acceptance.
```

LaTeX 源码诊断（`prose_diag.py`，对含预设问题的草稿和补充材料运行）：

```text
[Voice Consistency & Participles] (inspect sections marked <-- both)
    Introduction                                   we   1  impersonal   1  <-- both
  possible dangling participles: 1
    "Discretizing the operator, the"

[Notation Reuse] (symbols with multiple defining phrases across sections)
  $r$:
    Introduction                         the dimensionless mesh ratio $\alpha
    Auxiliary estimate                   the discrete residual norm at

[Hard-Coded Numbers] (candidates that should use \ref in main text)
  rp transition at X . As illustrated in Figure 1, the amplification

[Supplement Cross-References] (examples/heat_demo/supp.tex)
  "figure 2 of the main paper across longer horizons"  -> main has only 1 figures  <--
```

</details>

## 安装与试用

先克隆仓库：

```bash
git clone https://github.com/ricadolu67-alt/manuscript-skills.git
cd manuscript-skills
```

将需要的子目录复制到工具的技能目录，保留原目录名（不要把仓库根目录当作单个 skill 复制）。可以先只装核心 4 个，也可以一次全装：

Windows (PowerShell)：

```powershell
# 按所用工具修改目标目录：
# Codex: "$env:USERPROFILE\.codex\skills"
# Claude Code: "$env:USERPROFILE\.claude\skills"
# Gemini / Antigravity: "$env:USERPROFILE\.gemini\config\skills"
$dest = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Force $dest | Out-Null

# 安装全部 7 个：
Copy-Item -Recurse -Force skills\* $dest

# 如只安装核心 4 个，改跑下面这一行：
# 'science-ledger','paper-author','paper-figure','paper-editor' | ForEach-Object { Copy-Item -Recurse -Force "skills\$_" $dest }
```

macOS / Linux (Bash)：

```bash
# 按所用工具修改目标目录：~/.claude/skills、~/.codex/skills 或 ~/.gemini/config/skills
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"

# 安装全部 7 个：
cp -R skills/* "$DEST"/

# 如只安装核心 4 个：
# cp -R skills/science-ledger skills/paper-author skills/paper-figure skills/paper-editor "$DEST"/
```

重开会话确认工具已发现所需技能。如果写稿时希望参考自己常用期刊的文风，可按 [范文说明](skills/paper-author/exemplars/EXEMPLARS.md) 将合法持有的 2–3 篇论文放到本地 `skills/paper-author/exemplars/local/`（已在 `.gitignore` 与校验器中排除）。仓库不分发任何第三方论文全文。

### 本地运行全部 5 组检查脚本（无需大模型）

```bash
python -I skills/science-ledger/scripts/ledger_check.py \
  examples/heat_demo/LEDGER_PUBLIC.md --checks examples/heat_demo/checks.csv

python -I skills/paper-editor/scripts/prose_diag.py \
  examples/heat_demo/main_before.tex --supp examples/heat_demo/supp.tex

python -I skills/paper-figure/scripts/check_delivery.py \
  examples/heat_demo/fig_amplification.svg --width-mm 134.96 --height-mm 56.0 --strict

python -I skills/paper-literature/scripts/audit_matrix.py \
  examples/heat_demo/literature_matrix.csv --claims C1 C2

python -I skills/paper-verifier/scripts/compare_values.py \
  examples/heat_demo/numeric_checks.json
```

## 文档

- [使用指南](docs/USAGE.md)：三档渐进上手、复制即用的冷启动提示词、上下文隔离表与脚本参数。
- [架构设计](docs/ARCHITECTURE.md)：角色隔离、两层账本、五组脚本分工与跨模型约束设计。
- [端到端教学样例](examples/heat_demo/README.md)：1D 热传导稳定性示例（覆盖全部 5 组脚本）。
- [基础账本样例](skills/science-ledger/examples/quadratic_demo_LEDGER_PUBLIC.md)：二次函数改窄示例。
- [期刊制图规范](skills/paper-figure/references/journal_profiles.md)：JFM、PRL、ARMA、SPE Journal、WRR 等预设参数。
- [贡献指南](CONTRIBUTING.md)：目录同步规则、脱敏要求与提交前验证。

## 局限与边界

- 本项目只包含工作规范、模板和检查脚本，不附带模型、文献库、期刊 LaTeX 模板或编译环境。
- 脚本通过、画布 lint 无告警、编辑返回 `PASS` 或模拟外审无重大意见，均不替代独立科学证明复核、高倍率人工看图、作者批准或投稿授权。
- 本项目不自动在稿件、图件或报告里添加模型署名、贡献者声明或审批记录。

## 本地校验

Python 3.10+（核心校验与单测零外部依赖；如已安装 `matplotlib`、`pymupdf`、`pillow`，会自动一并运行实图与 PDF/PNG 闭环测试）：

```bash
python scripts/validate.py
python -m unittest discover -s tests -v
```

版本：`1.5.0` · 许可：[MIT License](LICENSE)
