# 贡献指南

欢迎通过 issue 反馈可复现的问题，或通过 pull request 提交改进。提交时请说明宿主工具、涉及的 skill、预期行为与实际行为，并附上脱敏后的最小样例。请勿提交凭据、私人稿件、审稿原文或未获再分发许可的第三方论文全文。

## 修改约定

- 保持七个模块（核心四件套：`science-ledger`、`paper-author`、`paper-figure`、`paper-editor`；专项三件套：`paper-literature`、`paper-verifier`、`paper-reviewer`）各自独立，不引入对外部私人技能或本机绝对路径的依赖。
- 避免把脚本通过、编译通过、编辑 `PASS`、模拟外审通过或模型自检写成科学认证、目检通过或投稿批准。
- 详细规则放在各模块的 `references/` 下，保持 `SKILL.md` 简洁；适合用代码核对的规则优先写进 `scripts/` 并补单元测试。
- 示例材料须明确标为教学用途，不把真实私人研究数据混入公开包。
- 不在生成稿件、图件或报告里自动添加作者署名、工具署名或 Co-authored-by。

## 提交前验证

修改后在仓库根目录运行：

```bash
python scripts/validate.py
python -m unittest discover -s tests -v
```

如果改动了 `paper-author` 与 `paper-editor` 共享的参考文件（`native_criteria.md`、`defensive_vs_native.md`、`ledger_fields.md`）或共享脚本（`scripts/prose_diag.py`），需保持两份一致。确认所有改动无误后，运行 `python scripts/validate.py --write-manifest` 更新 `MANIFEST.sha256`，再跑一次验证。

如需检查私人课题词，在仓库外保存规则文件，或在仓库根目录创建 `.deny-patterns.local`。Git 和清单都忽略后一个文件名。请勿把私人规则写进公开脚本或测试。

文件用 UTF-8 保存（允许 BOM），每行一条 Python 正则表达式。空行和以 `#` 开头的注释行会跳过。校验器只在显式传入 `--deny-patterns` 时读取规则，检查所有打包文本。命中时只报告规则行号和目标文件。刷新清单时也可在同一命令末尾加 `--write-manifest`。

```bash
python scripts/validate.py --deny-patterns .deny-patterns.local
```

GitHub Actions（`.github/workflows/validate.yml`）会在 Ubuntu 和 Windows 上运行纯标准库校验，并在 Ubuntu 独立任务中安装 `matplotlib`、`pymupdf`、`pillow` 跑全套测试，不会调用任何大模型 API。
