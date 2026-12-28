# Manuscript Skills

> **Rigorous in science. Free in writing.**

[中文 (Default)](README.md) · [English](README_EN.md) · [Usage Guide (ZH)](docs/USAGE.md) · [Architecture (ZH)](docs/ARCHITECTURE.md) · [Evaluation Notes (ZH)](docs/EVALUATION.md)

Modular Agent Skills and stdlib-first Python checkers for writing, illustrating, verifying, and stress-testing English LaTeX research manuscripts (especially applied mathematics, fluid mechanics, physics, and computational engineering venues such as JFM, PoF, PRL, ARMA, SPE Journal, and WRR).

> **Language note**: `paper-author` and `paper-editor` are written in English for English manuscripts. The other five operational guides (`science-ledger`, `paper-figure`, `paper-literature`, `paper-verifier`, `paper-reviewer`) and detailed docs are currently maintained in Chinese, while all Python scripts, JSON/CLI outputs, and tests are in English.

## Why this exists

LLM-assisted scientific writing tends to fail in two opposite directions: either smoothing over truth-changing conditions to sound fluent, or leaking verification anxiety into defensive filler (*"It is worth noting that..."*, *"does not imply..."*).

**Manuscript Skills** separates scientific accountability from prose freedom:
- **Strict on science**: a two-layer scientific claim ledger (`LEDGER_PUBLIC.md` vs `LEDGER_INTERNAL.md` + `checks.csv`) and deterministic Python scripts lock down equations, quantifiers, decimal tolerances, interval bounds, citation scope, and figure delivery specs.
- **Free on writing**: drafting and editing read only the public ledger plus surrounding manuscript context, focusing on peer-level clarity, author voice, and disciplined subtraction rather than rigid checklists.
- **Independent on critique**: verification (`paper-verifier`) and simulated peer review (`paper-reviewer`) run read-only and separate from drafting. See [docs/EVALUATION.md](docs/EVALUATION.md) for observations from the writing trials and the limits of same-model evaluation.

## Before / After (from the bundled textbook demo)

These illustrative passages adapt the [one-dimensional heat equation demo](examples/heat_demo/README.md). The first deliberately omits a condition on the grid.

**Before · An overstatement**

> It is shown that discrete $L^2$ stability holds if and only if $0 < r \le 1/2$, while exceeding this threshold triggers rapid amplification of alternating oscillations.

**After · Why the number of grid points matters**

> On a uniform periodic grid with constant diffusivity $\alpha>0$, let $r=\alpha\Delta t/\Delta x^2$ and $\theta=k\Delta x$. Each FTCS step multiplies the Fourier mode $e^{ij\theta}$ by $G(\theta)=1-4r\sin^2(\theta/2)$. For $0<r\le 1/2$, every multiplier lies in $[-1,1]$, so the discrete $L^2$ norm cannot increase.
>
> Why does parity matter? With an even number of grid points, the alternating mode $(-1)^j$ has $\theta=\pi$ and $G(\pi)=1-4r$. Its amplitude grows by a factor of $|1-4r|$ per step when $r>1/2$. This mode is absent when the number of grid points is odd. For example, with $N=3$ and $r=0.6$, both nonconstant modes have multiplier $-0.8$, so the scheme remains stable.

## Modules

Each skill is self-contained and can be installed individually (no external private skill dependencies):

- **Core 4**:
  - [`science-ledger`](skills/science-ledger/SKILL.md) (v0.8.3): build, bootstrap from an existing draft (`BOOTSTRAP`), or update two-layer claim ledgers + `ledger_check.py`.
  - [`paper-author`](skills/paper-author/SKILL.md) (v0.12.1): draft or restructure sections in context from `LEDGER_PUBLIC.md` + `prose_diag.py` (with `--check-sources` and `--json`).
  - [`paper-figure`](skills/paper-figure/SKILL.md) (v1.1.0): journal-targeted figure workflow (`journal_style.py`, `physstyle.py` + `ps.lint`) and export QA (`check_delivery.py` with per-resource PDF `font_embedding`, SVG text-node, and raster DPI checks).
  - [`paper-editor`](skills/paper-editor/SKILL.md) (v0.12): context-aware editing, subtraction polishing, and two-sided fidelity checking against `LEDGER_PUBLIC.md`.
- **Specialist 3 (optional)**:
  - [`paper-literature`](skills/paper-literature/SKILL.md) (v1.1.0): prior-art logical comparison ($A \Rightarrow B$ vs $C \Rightarrow D$) + `audit_matrix.py` (with `--inventory`).
  - [`paper-verifier`](skills/paper-verifier/SKILL.md) (v1.1.0): proof, numerical, interval-bound, batch-coverage, and citation verification + `compare_values.py` (`--summary`, `--require-complete`) and `check_bounds.py`.
  - [`paper-reviewer`](skills/paper-reviewer/SKILL.md) (v1.1.0): read-only simulated journal peer review with math short-path self-checks and independent second-opinion merging.

## Quick Install & Local Checks

```bash
git clone https://github.com/ricadolu67-alt/manuscript-skills.git
cd manuscript-skills

# Copy desired skills into ~/.claude/skills, ~/.codex/skills, or ~/.gemini/config/skills
mkdir -p "$HOME/.claude/skills"
cp -R skills/* "$HOME/.claude/skills/"

# Run full static package checks and unit tests (Python 3.10+, stdlib-only core)
python scripts/validate.py
python -m unittest discover -s tests -v
```

Version `1.6.0` · [MIT License](LICENSE)
