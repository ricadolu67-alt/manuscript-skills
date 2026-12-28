# Manuscript Skills

> **Rigorous in science. Free in writing.**
> **科学严谨，写作自由。**

[中文](README.md) · [English](README_EN.md) · [使用指南](docs/USAGE.md) · [架构设计](docs/ARCHITECTURE.md) · [实验依据](docs/EVALUATION.md)

让 AI 像领域内母语学者一样写英文科研论文——**去 AI 味、去翻译腔、不写八股文**，同时靠两层科学账本与确定性 Python 脚本守住公式、数据、图表与成立条件。

面向英文 LaTeX 科研稿件（尤其数理、流体力学、物理与工程计算期刊，如 JFM、PoF、PRL、ARMA、SPE Journal、WRR），也可用于一般实验或算法论文。**不需要一次装完或学完全部七个模块**，每个技能都能单独使用。

---

## 一眼看懂区别（Before / After）

以下两段改编自[一维热传导教学样例](examples/heat_demo/README.md)。初稿有意漏掉一个条件。读者能否看出，为什么判断稳定性时需要知道周期网格的点数是奇数还是偶数？

**Before · 初稿把充分条件写成了所有网格上的充要条件**
> *We examine the explicit forward-time central-space scheme for the one-dimensional heat equation on a uniform periodic grid with constant diffusivity. It is shown that discrete $L^2$ stability holds if and only if $0 < r \le 1/2$, while exceeding this threshold triggers rapid amplification of alternating oscillations. Discretizing the operator, the scheme exhibits a sharp transition at $r = 1/2$. These results highlight the importance of choosing a small time step.*

**After · 从交替模态解释偶数网格的条件**

> On a uniform periodic grid with constant diffusivity $\alpha>0$, let $r=\alpha\Delta t/\Delta x^2$ and $\theta=k\Delta x$. Each FTCS step multiplies the Fourier mode $e^{ij\theta}$ by $G(\theta)=1-4r\sin^2(\theta/2)$. For $0<r\le 1/2$, every multiplier lies in $[-1,1]$, so the discrete $L^2$ norm cannot increase.
>
> Why does parity matter? With an even number of grid points, the alternating mode $(-1)^j$ has $\theta=\pi$ and $G(\pi)=1-4r$. Its amplitude grows by a factor of $|1-4r|$ per step when $r>1/2$. This mode is absent when the number of grid points is odd. For example, with $N=3$ and $r=0.6$, both nonconstant modes have multiplier $-0.8$, so the scheme remains stable.

- **为什么普通 AI 容易写偏？** 要么追求流畅时把“偶数网格”这种决定真假的条件顺手扔掉，要么为了怕犯错而满屏堆砌 `It is worth noting that` / `does not imply` 这类防御性套话。
- **这套工具怎么解决？** 把铁律留在**科学账本与确定性脚本**一端，把节奏、取舍与留白的自由还给**写作与编辑**一端（设计由来与盲测教训见 [docs/EVALUATION.md](docs/EVALUATION.md)）。

---

## 核心理念

1. **科学事实严格约束**：`science-ledger` 把“主张成立的真实条件”与“内部核验进度”拆成两层文件；作者与制图只读对外层 `LEDGER_PUBLIC.md`，不把内部疑虑泄成正文里的怯懦套话。
2. **写作表达充分自由**：`paper-author` 与 `paper-editor` 在不突破账本边界的前提下，强调结合相邻上下小节通读、保留作者声音、用减法去掉冗余套话与次级数字。
3. **核验与评价保持独立**：数值、区间界、引证、符号冲突、PDF 嵌入字体等机械核对交给纯 Python 脚本；深度验证（`paper-verifier`）与目标期刊模拟外审（`paper-reviewer`）独立执行，不替代人工判断。

---

## 按手头材料直接开始（三个最轻入口）

不必从零学完七个模块，挑离你最近的一步即可：

| 你手里现在有什么 | 最省事的用法 |
|---|---|
| **写了一半或已写完的 `.tex` 草稿，想去掉 AI 腔并查隐性漏条件** | 直接跑 `prose_diag.py` 体检，或用 `science-ledger` 的 `BOOTSTRAP` 模式从现稿逆向抽一版轻量 `LEDGER_PUBLIC.md`，再交 `paper-editor` 做减法编辑与双向核查 |
| **只有推导笔记、代码与数据，准备起草一节或整篇正文** | 用 `science-ledger` 从材料中整理公开账本，再由 `paper-author` 结合相邻小节起草。机制尚不清楚时可选用[独立解释](docs/USAGE.md#使用时的三条经验) |
| **只想画一张符合期刊规范的图，或投稿前做一次硬核体检** | 零账本直接用 `paper-figure` 制图与验收，或新开干净会话用 `paper-reviewer` 做目标期刊模拟外审 |

可直接复制的开场提示词见 [使用指南](docs/USAGE.md)。

---

## 快速安装

先克隆仓库：

```bash
git clone https://github.com/ricadolu67-alt/manuscript-skills.git
cd manuscript-skills
```

将 `skills/` 下的子目录复制到所用工具的技能目录（保留原目录名，不要把仓库根目录当作单个 skill 复制）。可一次装全 7 个，也可先装核心 4 个：

**Windows (PowerShell)：**

```powershell
# 按所用工具修改目标目录：
# Codex: "$env:USERPROFILE\.codex\skills"
# Claude Code: "$env:USERPROFILE\.claude\skills"
# Gemini / Antigravity: "$env:USERPROFILE\.gemini\config\skills"
$dest = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Force $dest | Out-Null

# 安装全部 7 个：
Copy-Item -Recurse -Force skills\* $dest

# 如只安装核心 4 个，改跑这一行：
# 'science-ledger','paper-author','paper-figure','paper-editor' | ForEach-Object { Copy-Item -Recurse -Force "skills\$_" $dest }
```

**macOS / Linux (Bash)：**

```bash
# 按所用工具修改目标目录：~/.claude/skills、~/.codex/skills 或 ~/.gemini/config/skills
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"

# 安装全部 7 个：
cp -R skills/* "$DEST"/

# 如只安装核心 4 个：
# cp -R skills/science-ledger skills/paper-author skills/paper-figure skills/paper-editor "$DEST"/
```

> **自带范文（可选）**：仓库不分发任何第三方论文全文。如果希望写稿时参考自己常投期刊的语感，可按 [范文说明](skills/paper-author/exemplars/EXEMPLARS.md) 将合法持有的 2–3 篇论文放到本地 `skills/paper-author/exemplars/local/`（已在 `.gitignore` 与校验器中自动排除）。

---

## 七个模块与配套脚本

仓库分为**核心 4 件套**（日常写稿、画图与减法保真编辑）和**专项 3 件套**（深度查新、严格核验与独立模拟外审），全部独立自包含，不依赖任何第三方私有技能目录：

```mermaid
flowchart LR
    subgraph Pre["专项上游（按需）"]
        LIT["paper-literature<br/>查新与先例比对"]
        VER["paper-verifier<br/>证明 / 数值 / 区间 / 引文核验"]
    end

    SL["science-ledger<br/>两层科学账本"]
    PA["paper-author<br/>同行母语起草与重构"]
    PF["paper-figure<br/>期刊制图与落版验收"]
    PE["paper-editor<br/>上下文减法与双向保真"]
    REV["paper-reviewer<br/>目标期刊独立模拟外审"]

    LIT --> SL
    VER --> SL
    SL -- "LEDGER_PUBLIC.md" --> PA
    SL -- "LEDGER_PUBLIC.md" --> PF
    PA --> PE
    PF --> PE
    PE --> REV
    REV -. "审稿意见入账" .-> SL
```

### 核心 4 个技能

| 技能 | 版本 | 负责什么 | 不负责什么 |
|---|---|---|---|
| [`science-ledger`](skills/science-ledger/SKILL.md) | v0.8.3 | 现稿逆向起账（`BOOTSTRAP`）、建/改两层账本、挖掘 `mechanism`、判断科学就绪度 | 不写论文正文 |
| [`paper-author`](skills/paper-author/SKILL.md) | v0.12.1 | 基于 `LEDGER_PUBLIC.md` 与相邻上下文起草/重构自然英文正文，做结果间自洽自查 | 不读内部核验日志，不自行补造结果 |
| [`paper-figure`](skills/paper-figure/SKILL.md) | v1.1.0 | 按 JFM、PRL、ARMA、SPE Journal、WRR 等规范制作可复现图件并检查尺寸、字体嵌入与 DPI | 不编造数据，不替代人工目检 |
| [`paper-editor`](skills/paper-editor/SKILL.md) | v0.12 | 结合上下文做减法润色、去防御套话，对照账本双向核查越界与写弱 | 不自行改动科学结论 |

### 专项 3 个技能（按需选用）

| 技能 | 版本 | 负责什么 | 不负责什么 |
|---|---|---|---|
| [`paper-literature`](skills/paper-literature/SKILL.md) | v1.1.0 | 先行工作检索、逐定理逻辑蕴含比对（$A \Rightarrow B$ vs $C \Rightarrow D$）与阅读清单分层核对 | 不改稿，不从零命中推出首创 |
| [`paper-verifier`](skills/paper-verifier/SKILL.md) | v1.1.0 | 证明查错、精确十进制与保守区间界核对、批量覆盖、原页口径与书目/DOI/引文支持核验 | 不改稿，不自动更新账本 |
| [`paper-reviewer`](skills/paper-reviewer/SKILL.md) | v1.1.0 | 脱离内部日志的目标期刊模拟外审、数学短路径自检、阻断性另判与独立复审合并 | 不代写审稿回复或改动原稿 |

### 确定性 Python 检查脚本（核心零外部依赖）

| 脚本 | 依赖 | 检查内容 |
|---|---|---|
| `skills/science-ledger/scripts/ledger_check.py` | 仅标准库 | 对外账本防泄密、字段与引用闭合、重复表头拦截、`checks.csv` 关口聚合 |
| `skills/paper-editor/scripts/prose_diag.py` | 仅标准库 | 递归检查 LaTeX（含 `--supp`、`--json`、`--check-sources`、`--require-main`/`--require-supp`）：符号重定义、语态混用、悬垂分词、硬编码编号与源链路覆盖 |
| `skills/paper-figure/scripts/physstyle.py` + `journal_style.py` + `check_delivery.py` | 路由与 SVG 零依赖；画图/PDF/PNG 按需装 `matplotlib`、`pymupdf`、`pillow` | 期刊栏宽与字体路由、Matplotlib 画布 `ps.lint`、导出 PDF 逐资源字体嵌入（`font_embedding`）/最小字号、SVG 文本节点、PNG 分辨率与 SHA-256 |
| `skills/paper-literature/scripts/audit_matrix.py` | 仅标准库 | 校验文献比对 CSV（支持 `--inventory` 独立阅读日志核对），拦截仅凭摘要给出非 `UNRESOLVED` 结论的记录 |
| `skills/paper-verifier/scripts/compare_values.py` + `check_bounds.py` | 仅标准库 | 基于 `Decimal`/`Fraction` 的精确标量容差核对（支持 `--summary`、`--require-complete`）与保守十进制闭区间/舍入界严格判定 |

---

## 教学示例与本地体验（无需大模型）

下面是由 [examples/heat_demo/plot_amplification.py](examples/heat_demo/plot_amplification.py) 生成的 JFM 风格教学示例图（134.96 mm 栏宽，固定 `svg.hashsalt` 可逐字节复现，通过 `ps.lint` 与 `check_delivery.py --strict`）：

![1D heat-equation amplification factor rendered in JFM style](examples/heat_demo/fig_amplification.svg)

克隆仓库后，可以直接运行全部 6 条确定性检查命令体验完整检查链：

```bash
python -I skills/science-ledger/scripts/ledger_check.py \
  examples/heat_demo/LEDGER_PUBLIC.md --checks examples/heat_demo/checks.csv

python -I skills/paper-editor/scripts/prose_diag.py \
  examples/heat_demo/main_before.tex --supp examples/heat_demo/supp.tex

python -I skills/paper-figure/scripts/check_delivery.py \
  examples/heat_demo/fig_amplification.svg --width-mm 134.96 --height-mm 56.0 --strict

python -I skills/paper-literature/scripts/audit_matrix.py \
  examples/heat_demo/literature_matrix.csv --claims C1 C2 \
  --inventory examples/heat_demo/reading_inventory.csv

python -I skills/paper-verifier/scripts/compare_values.py \
  --summary --require-complete examples/heat_demo/numeric_checks.json

python -I skills/paper-verifier/scripts/check_bounds.py \
  examples/heat_demo/bounds_checks.json
```

---

## 文档与验证

- [使用指南](docs/USAGE.md)：三档渐进上手、复制即用的冷启动提示词、上下文隔离表与脚本参数。
- [架构设计](docs/ARCHITECTURE.md)：角色权限隔离、两层账本、确定性脚本分工与三层约束体系。
- [实验依据](docs/EVALUATION.md)：写作取舍、可选的独立解释与同模型盲评的局限。
- [端到端教学样例](examples/heat_demo/README.md) · [基础账本样例](skills/science-ledger/examples/quadratic_demo_LEDGER_PUBLIC.md) · [期刊制图规范](skills/paper-figure/references/journal_profiles.md) · [贡献指南](CONTRIBUTING.md)。

本地校验与单元测试（Python 3.10+，核心测试零外部依赖；若已装 `matplotlib`、`pymupdf`、`pillow` 将自动加跑实图与 PDF/PNG 闭环测试）：

```bash
python scripts/validate.py
python -m unittest discover -s tests -v
```

## 局限与边界

- 本项目只提供工作规范、模板与只读静态检查脚本，不附带模型、文献库、第三方论文范文或期刊 LaTeX 模板。
- 脚本通过、画布 `ps.lint` 无告警、编辑返回 `PASS` 或模拟外审无重大意见，均**不替代**独立科学证明复核、高倍率人工看图、作者批准或投稿授权。
- 本项目不自动在稿件、图件或报告里添加模型署名、贡献者声明或审批记录。

版本：`1.6.0` · 许可：[MIT License](LICENSE)
