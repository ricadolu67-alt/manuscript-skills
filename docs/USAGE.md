# 使用指南

## 三档渐进上手

不需要第一次就跑完整套七模块流程，按当前需要从最轻的一档开始即可：

1. **第 1 档（零账本直接使用）**：不建任何账本，直接对现有 `.tex` 跑 `prose_diag.py`，或单独调用 `paper-figure` 改图、`paper-reviewer` 做模拟审稿、`paper-literature` 核查某条引文或查新、`paper-verifier` 核对一段推导或数值。
2. **第 2 档（从现有草稿逆向起账）**：手里已经有一篇写了一半或写完的稿子时，用 `science-ledger` 的 `BOOTSTRAP` 模式从现稿的摘要、定理、公式和图注里反推出一份轻量 `LEDGER_PUBLIC.md`，先把核心主张、条件和缺口摊开，再按需改写或编辑。
3. **第 3 档（完整隔离闭环）**：准备冲顶刊或应对大修返修时，启用完整两层账本、`checks.csv`、独立会话隔离、`paper-verifier` 复算与 `paper-reviewer` 模拟盲审。

> 三个“检查类”技能的分工：改文风并对照账本查越界/漏写用 **`paper-editor`**；核查推导、数值、证书或脚本本身对不对用 **`paper-verifier`**；模拟目标期刊外部审稿人挑拒稿级硬伤用 **`paper-reviewer`**。

## 冷启动提示词（按手头材料直接复制）

以下用 `$skill-name` 示意调用方式；如果所用工具不支持 `$` 语法，直接从技能列表选择或写出技能名称即可。

### 场景 1：已有现稿，想逆向抽一份轻量账本

```text
使用 $science-ledger 的 BOOTSTRAP 模式。
读取我提供的现稿（摘要、定理、主要公式与图注），反推出一版轻量 LEDGER_PUBLIC.md。
先不建完整 checks.csv，直接在对话中标出明显缺少前提条件、断言强度不清或前后口径不一致的地方。
保留原稿，不修改正文。
```

### 场景 2：只有笔记、推导和代码，准备整理贡献

```text
使用 $science-ledger 的 BUILD 模式。
根据提供的笔记、推导和计算结果，整理核心贡献、成立条件与证据范围。
将 LEDGER_PUBLIC.md、LEDGER_INTERNAL.md 和 checks.csv 输出到新目录。
保留原材料；未授权的新计算只列为建议，不要执行。
完成后运行 ledger_check.py 检查账本结构和隔离边界。
```

### 场景 3：已有对外账本，起草或改写一节

```text
使用 $paper-author 的 SECTION 模式，为目标期刊重写 Introduction。
所有科学断言以提供的 LEDGER_PUBLIC.md 为准。
只读当前待改稿和与账本一致的图件，不读内部账本或检查记录。
保留原稿另存新文件；局部修改不需要重新生成未变动的辅助笔记。
缺少科学支持的地方记为账本更新请求，不要自己补造结论。
```

### 场景 4：按期刊规范制作、返修或验收图件（有无账本均可）

```text
使用 $paper-figure 为 JFM（或 SPE Journal / PRL / ARMA）制作/返修图 2。
对照提供的稿件公式、真实数据与绘图脚本（如有 LEDGER_PUBLIC.md 则只读相关条目），区分计算结果与示意元素。
用 scripts/physstyle.py 按落版宽度导出 PDF、SVG 和 600 dpi PNG，
导出前跑 ps.lint，导出后跑 check_delivery.py 检查尺寸、字体和分辨率。
保留原始数据与旧版本，不修改正文。
```

### 场景 5：编辑去 AI 腔并对照账本双向核查

```text
使用 $paper-editor 的 FULL 模式。
输入为当前稿件、同版 LEDGER_PUBLIC.md、单独提取的 I7 评审遗留项，以及可选的 EDITOR_HANDOFF.md。
保留原稿，输出编辑稿、修改说明和 CHECK_REPORT.md。
不读完整内部账本、原始核验日志或完整 AUTHOR_NOTES.md。
LaTeX 稿件可先跑 prose_diag.py 辅助检查；编译和字体环境问题与内容判定分开写。
```

### 场景 6：深度查新、定向核验或投稿前模拟外审（专项 3 件套）

```text
# 深度查新与先例比对：
使用 $paper-literature 核查主张 C1 与最接近先行工作的逻辑包含关系。
只基于实际读到的原文页段下结论，仅见摘要的标记为 UNRESOLVED；输出可回查依据，不改稿。

# 证明或数值核验：
使用 $paper-verifier 的 PROOF / NUMERICAL 模式核查定理 2 的必要前提与表 1 数值一致性。
只读核查已有推导与日志，不修改原始数据；标量比对使用 compare_values.py，逐项标注 PASS/FAIL/NOT_CHECKED。

# 投稿前模拟外审（建议新开干净会话）：
使用 $paper-reviewer 站在目标期刊外部审稿人视角审阅当前主文与补充材料。
只读审稿人可见材料，按影响排序指出会改变结论、复现或工程选择的实质问题及最小关闭条件；不改稿。
```

## 脚本命令

```bash
# 1. 校验对外账本与 checks.csv 关口状态（支持 --json）
python -I skills/science-ledger/scripts/ledger_check.py LEDGER_PUBLIC.md --checks checks.csv

# 2. 检查 LaTeX 源码与补充材料引用（支持 --json 与 --check-sources / --require-main）
python -I skills/paper-editor/scripts/prose_diag.py MAIN.tex --supp SUPP.tex
python -I skills/paper-editor/scripts/prose_diag.py MAIN.tex --check-sources --supp SUPP.tex

# 3. 查询目标期刊默认栏宽与字体，并检查导出的 PDF / SVG / PNG 交付物（含逐资源 font_embedding）
python -I skills/paper-figure/scripts/journal_style.py "JFM"
python -I skills/paper-figure/scripts/check_delivery.py fig1.pdf fig1.svg fig1.png \
  --width-mm 134.96 --dpi 600 --min-pt 7.5

# 4. 校验文献查新证据矩阵 CSV（可选 --inventory 独立阅读日志）
python -I skills/paper-literature/scripts/audit_matrix.py matrix.csv --claims C1 C2 --inventory readings.csv

# 5. 精确十进制标量容差核对与保守区间严格界核验
python -I skills/paper-verifier/scripts/compare_values.py --summary --require-complete checks.json
python -I skills/paper-verifier/scripts/check_bounds.py bounds.json
```

说明：
- `ledger_check.py` 只检查账本结构、防泄密与 CSV 状态聚合，不判断数学证明或实验本身是否正确。
- `prose_diag.py` 会把缺失的 `\input`/`\include` 文件列在顶部警告里；分号密度、图注字数、浮动体词距属于非绑定提示，用来提醒复读，不是硬门槛。
- `physstyle.lint` 和 `check_delivery.py` 只负责程序化检查，不能代替打开成图做高倍率目检。
- `audit_matrix.py` 与 `compare_values.py` 只核对证据标注规范和精确数值偏差，不验证检索是否穷尽或代码实现是否无误。

## 上下文隔离

不同角色最好开新的独立会话（或用支持隔离上下文的子代理），防止模型看到不该看的文件：

| 角色 | 传入材料 | 不要传入 |
|---|---|---|
| `paper-literature` | 待查主张、必要通用检索词、已授权文献 | 未公开原稿全文、内部记录或敏感数据 |
| `paper-verifier` | 待核主张、推导、代码、日志与原始数据 | 未获授权的修改权限 |
| `science-ledger` | 授权范围内的笔记、推导、数据、评审意见、查新与核验结果 | 无关私密文件与凭据 |
| `paper-author` | `LEDGER_PUBLIC.md`、目标稿型、按需现稿与图件、自有范文 | `LEDGER_INTERNAL.md`、`checks.csv`、核验日志 |
| `paper-figure` | `LEDGER_PUBLIC.md` 相关条目、图简报、真实脚本与数据 | `LEDGER_INTERNAL.md`、无关稿件 |
| `paper-editor` | 当前稿、同版 `LEDGER_PUBLIC.md`、I7 单独摘录、可选交接摘录 | 完整内部账本、完整作者笔记、原始检查日志 |
| `paper-reviewer` | 审稿人可见的主文、图件、补充材料及公开入口 | `LEDGER_INTERNAL.md`、内部核验日志（严格盲审时） |

## 使用时的三条经验

关于不同模型对约束密度的差异、写作减法与同模型盲评偏差，见 [架构设计](ARCHITECTURE.md) 与 [实验依据](EVALUATION.md)。实际使用时把握三条即可：

1. **科学真值（Tier A）和去防御底线（Tier B）不妥协**，风格诊断（Tier C）和 `prose_diag.py` 数值只做参考；
2. **起草时先给主笔足够的上下文。** 用 `science-ledger` 整理公开账本，再让 `paper-author` 结合相邻小节成稿。若物理机制还不清楚，可选用两三个独立会话，各自写几句解释。核对数值与条件后，由主笔决定取舍。
3. **小改小修不要跑全流程**——改一段话或一张图时，明确告诉模型只需返回修改后的文本或图件及简短说明，不必重写 `TALK_NOTE.md` 或覆盖率大表。

## 返工判定

`CHECK_REPORT.md` 里的结论按严重程度取最高项：`RETURN_TO_LEDGER` > `RETURN_TO_AUTHOR` > `FIX` > `PASS`。返工通常控制在两轮以内，仍未解决的问题直接留给作者本人决定。编译或工具链故障单列在 `Environment:` 行，不替代内容结论。
