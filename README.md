# Manuscript Skills

一套用于英文科研论文写作、制图与核查的模块化 Agent Skills，附带三组 Python 静态检查脚本。

主要用来减少大模型写稿和制图时的常见问题：遗漏前提或过度保守、改稿后的符号冲突与图号错位，以及期刊图件的栏宽和版式不一致。默认面向英文 LaTeX 论文，说明文档为中文，核心账本和核查流程也可用于一般实验或工程稿件。

## 工作流程

整个流程拆成四个独立技能，靠 `LEDGER_PUBLIC.md` 串联。写稿和制图只读对外账本，不读内部核验日志和未决疑虑，避免内部审查过程中的不确定性直接变成正文里的防御性措辞。

```mermaid
flowchart LR
    Raw["研究材料 / 数据 / 审稿意见"] --> SL["science-ledger<br/>整理结论与边界"]
    SL -- "LEDGER_PUBLIC.md" --> PA["paper-author<br/>起草与重构正文"]
    SL -- "LEDGER_PUBLIC.md" --> PF["paper-figure<br/>期刊制图与验收"]
    PA --> PE["paper-editor<br/>编辑与双向核查"]
    PF --> PE
    PE -. "需补充证据或改窄" .-> SL
    PE -. "需调整叙事结构" .-> PA
```

整体架构取舍、隔离边界和分层约束说明见 [架构设计](docs/ARCHITECTURE.md)。

## 模块组成

### 四个技能

各模块自包含，按当前任务单独调用即可，不需要每次跑完全流程。

| 技能 | 版本 | 适用场景 | 不负责的内容 |
|---|---|---|---|
| `science-ledger` | v0.8.1 | 写稿前整理贡献与条件；有新结果或审稿意见时更新主张；检查科学就绪度 | 不写论文正文 |
| `paper-author` | v0.11 | 根据 `LEDGER_PUBLIC.md` 起草全稿、改写小节或重组论证结构 | 不读内部核验日志，不自行补充结果 |
| `paper-figure` | v1.0.0 | 按期刊栏宽与风格制作可复现图件、区分计算与示意、返修和落版验收 | 不编造数据，不替代人工目检 |
| `paper-editor` | v0.11 | 改写稿件节奏、删减防御性套话、对照账本双向核查越界与漏写 | 不自行改动科学结论 |

### 配套检查脚本

模型擅长推理和改写，但做计数、查重名符号、核对字体嵌入和 CSV 逻辑并不稳定。这些部分拆出来交给了 Python 脚本：

| 脚本 | 依赖 | 检查内容 |
|---|---|---|
| `skills/science-ledger/scripts/ledger_check.py` | 仅 Python 3.10+ 标准库 | 对外账本是否混入内部状态或本机路径、字段与引用是否闭合、`checks.csv` 关口计算 |
| `skills/paper-editor/scripts/prose_diag.py` | 仅 Python 3.10+ 标准库 | 递归读取 LaTeX（含 `\input` 和 `--supp`），提示符号重定义、同节语态混用、悬垂分词、硬编码图号、补充材料错号 |
| `skills/paper-figure/scripts/physstyle.py` + `journal_style.py` + `check_delivery.py` | 路由与 SVG 零依赖；绘图/PDF/PNG 按需安装 `matplotlib`、`pymupdf`、`pillow` | 期刊栏宽与字体路由、Matplotlib 画布检查（`ps.lint`）、导出 PDF/SVG/PNG 的落版尺寸、嵌入字体、字号与 DPI 核对 |

## 示例

下面是一张用 [examples/heat_demo/plot_amplification.py](examples/heat_demo/plot_amplification.py) 生成的 JFM 风格教学示例图（134.96 mm 栏宽，通过 `ps.lint` 和 `check_delivery.py --strict` 检查）：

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

## 安装与使用

克隆仓库后，把 `skills/` 下的四个子目录复制到所用工具的技能目录，保留原目录名（不要把仓库根目录当作单个 skill 复制）：

```bash
git clone https://github.com/ricadolu67-alt/manuscript-skills.git
cd manuscript-skills
```

Windows (PowerShell)：

```powershell
# 按实际工具修改目标目录：
# Codex: "$env:USERPROFILE\.codex\skills"
# Claude Code: "$env:USERPROFILE\.claude\skills"
# Gemini / Antigravity: "$env:USERPROFILE\.gemini\config\skills"
$dest = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item -Recurse -Force skills\* $dest
```

macOS / Linux (Bash)：

```bash
# 按实际工具修改目标目录：~/.claude/skills、~/.codex/skills 或 ~/.gemini/config/skills
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"
cp -R skills/* "$DEST"/
```

重开会话确认工具已识别四个技能。最小提示词和会话隔离方法见 [使用指南](docs/USAGE.md)。

如果希望在写稿时参考自己常用期刊的文风，可以按 [范文说明](skills/paper-author/exemplars/EXEMPLARS.md) 将合法持有的 2–3 篇论文放到本地 `skills/paper-author/exemplars/local/`（已在 `.gitignore` 和校验器中排除）。仓库不随包分发任何第三方论文全文。

### 运行本地教学样例

以下命令不依赖大模型 API，在仓库根目录可直接运行：

```bash
python -I skills/science-ledger/scripts/ledger_check.py \
  examples/heat_demo/LEDGER_PUBLIC.md \
  --checks examples/heat_demo/checks.csv

python -I skills/paper-editor/scripts/prose_diag.py \
  examples/heat_demo/main_before.tex \
  --supp examples/heat_demo/supp.tex

python -I skills/paper-figure/scripts/journal_style.py "SPE Journal"

python -I skills/paper-figure/scripts/check_delivery.py \
  examples/heat_demo/fig_amplification.svg \
  --width-mm 134.96 --height-mm 56.0 --strict
```

## 文档

- [架构设计](docs/ARCHITECTURE.md)：角色隔离、两层账本、确定性检查分工与跨模型约束设计。
- [使用指南](docs/USAGE.md)：模式选择、最小提示词、上下文权限表与脚本参数。
- [端到端教学样例](examples/heat_demo/README.md)：1D 热传导稳定性示例（含账本、草稿、绘图脚本和示例核查报告）。
- [基础账本样例](skills/science-ledger/examples/quadratic_demo_LEDGER_PUBLIC.md)：二次函数改窄示例。
- [期刊制图规范](skills/paper-figure/references/journal_profiles.md)：JFM、PRL、ARMA、SPE Journal、WRR 等预设参数。
- [贡献指南](CONTRIBUTING.md)：维护规范与提交前检查。

## 局限与边界

- 本项目只包含工作规范、模板和检查脚本，不附带模型、文献库、期刊 LaTeX 模板或编译环境。
- 账本检查通过、画布 lint 无告警或 `CHECK` 返回 `PASS`，仅表示所检查的规则项满足要求，不能替代科学证明复核、高倍率人工看图、作者批准或投稿授权。
- 本项目不自动在稿件、图件或报告里添加模型署名、贡献者声明或审批记录。

## 本地校验

Python 3.10+（无需额外依赖；如果环境装有 `matplotlib`、`pymupdf`、`pillow`，会自动一并运行实图与 PDF/PNG 验收测试）：

```bash
python scripts/validate.py
python -m unittest discover -s tests -v
```

版本：`1.4.0` · 许可：[MIT License](LICENSE)
