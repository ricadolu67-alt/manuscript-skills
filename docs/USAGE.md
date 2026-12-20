# 使用指南

## 按需求选入口

| 当前情况 | 使用模块与模式 |
|---|---|
| 手头有笔记、推导或数据，还没整理成账本 | `science-ledger` BUILD |
| 出现新结果、修改了条件或收到审稿意见 | `science-ledger` UPDATE（只改受影响条目） |
| 判断当前材料在科学上是否具备投稿条件 | `science-ledger` READINESS |
| 已有 `LEDGER_PUBLIC.md`，起草全稿或写其中一节 | `paper-author` DRAFT / SECTION |
| 已有初稿，想按账本重新梳理结构 | `paper-author` RESTRUCTURE |
| 按目标期刊制作、返修或验收图件 | `paper-figure` |
| 润色改写、排查 AI 腔或投稿前对照账本核查 | `paper-editor` EDIT / AI_READ / CHECK / FULL |

如果是没有账本的普通段落语言润色、投稿附信或审稿回复信，直接用宿主工具的常规能力或其他专用技能即可，不需要强行套这套流程。

## 常用提示词示例

下面用 `$skill-name` 示意调用方式；如果所用工具不支持 `$` 语法，直接从技能列表选中或写出技能名称即可。

### 整理科学账本

```text
使用 $science-ledger 的 BUILD 模式。
根据提供的笔记、推导和计算结果，整理核心贡献、成立条件与证据范围。
将 LEDGER_PUBLIC.md、LEDGER_INTERNAL.md 和 checks.csv 输出到新目录。
保留原材料；未授权的新计算只列为建议，不要执行。
完成后运行 ledger_check.py 检查账本结构和隔离边界。
```

### 从账本写稿

```text
使用 $paper-author 的 SECTION 模式，为目标期刊重写 Introduction。
所有科学断言以提供的 LEDGER_PUBLIC.md 为准。
只读当前待改稿和与账本一致的图件，不读内部账本或检查记录。
保留原稿另存新文件；局部修改不需要重新生成未变动的辅助笔记。
缺少科学支持的地方记为账本更新请求，不要自己补造结论。
```

### 制作或验收图件

```text
使用 $paper-figure 为 JFM（或 SPE Journal / PRL / ARMA）制作/返修图 2。
对照 LEDGER_PUBLIC.md、真实数据和绘图脚本，区分计算结果与示意元素。
用 scripts/physstyle.py 按落版宽度导出 PDF、SVG 和 600 dpi PNG，
导出前跑 ps.lint，导出后跑 check_delivery.py 检查尺寸、字体和分辨率。
保留原始数据与旧版本，不修改正文。
```

### 编辑与双向核查

```text
使用 $paper-editor 的 FULL 模式。
输入为当前稿件、同版 LEDGER_PUBLIC.md、单独提取的 I7 评审遗留项，以及可选的 EDITOR_HANDOFF.md。
保留原稿，输出编辑稿、修改说明和 CHECK_REPORT.md。
不读完整内部账本、原始核验日志或完整 AUTHOR_NOTES.md。
LaTeX 稿件可先跑 prose_diag.py 辅助检查；编译和字体环境问题与内容判定分开写。
```

## 脚本命令

```bash
# 校验对外账本与 checks.csv 关口状态（支持 --json）
python -I skills/science-ledger/scripts/ledger_check.py LEDGER_PUBLIC.md --checks checks.csv

# 检查 LaTeX 源码与补充材料引用（支持 --json）
python -I skills/paper-editor/scripts/prose_diag.py MAIN.tex --supp SUPP.tex

# 查询目标期刊默认栏宽与字体
python -I skills/paper-figure/scripts/journal_style.py "JFM"

# 检查实际导出的 PDF / SVG / PNG 交付物（PDF 需 PyMuPDF，PNG/TIFF 需 Pillow，SVG 零依赖）
python -I skills/paper-figure/scripts/check_delivery.py fig1.pdf fig1.svg fig1.png \
  --width-mm 134.96 --dpi 600 --min-pt 7.5
```

说明：
- `ledger_check.py` 只检查账本结构、防泄密与 CSV 状态聚合，不判断数学证明或实验本身是否正确。
- `prose_diag.py` 会把缺失的 `\input`/`\include` 文件列在顶部警告里；分号密度、图注字数、浮动体词距属于非绑定提示，用来提醒复读，不是硬门槛。
- `physstyle.lint` 和 `check_delivery.py` 只负责程序化检查，不能代替打开成图做高倍率目检。

## 上下文隔离

不同角色最好开新的独立会话（或用支持隔离上下文的子代理），防止模型看到不该看的文件：

| 角色 | 传入材料 | 不要传入 |
|---|---|---|
| `science-ledger` | 授权范围内的笔记、推导、数据、评审意见 | 无关私密文件与凭据 |
| `paper-author` | `LEDGER_PUBLIC.md`、目标稿型、按需现稿与图件、自有范文 | `LEDGER_INTERNAL.md`、`checks.csv`、核验日志 |
| `paper-figure` | `LEDGER_PUBLIC.md` 相关条目、图简报、真实脚本与数据 | `LEDGER_INTERNAL.md`、无关稿件 |
| `paper-editor` | 当前稿、同版 `LEDGER_PUBLIC.md`、I7 单独摘录、可选交接摘录 | 完整内部账本、完整作者笔记、原始检查日志 |

## 使用时的两条经验

关于不同模型对约束密度的差异与分层设计，见 [架构设计](ARCHITECTURE.md)。实际使用时把握两条即可：

1. **科学真值（Tier A）和去防御底线（Tier B）不妥协**，风格诊断（Tier C）和 `prose_diag.py` 数值只做参考；
2. **小改小修不要跑全流程**——改一段话或一张图时，明确告诉模型只需返回修改后的文本或图件及简短说明，不必重写 `TALK_NOTE.md` 或覆盖率大表。

## 返工判定

`CHECK_REPORT.md` 里的结论按严重程度取最高项：`RETURN_TO_LEDGER` > `RETURN_TO_AUTHOR` > `FIX` > `PASS`。返工通常控制在两轮以内，仍未解决的问题直接留给作者本人决定。编译或工具链故障单列在 `Environment:` 行，不替代内容结论。
