# Teaching Example: 1D Explicit Heat-Equation Stability

This folder holds a self-contained textbook example (von Neumann stability of the 1D forward-time central-space scheme for the heat equation). It is not original research; it lets you run all bundled checks locally and see how `LEDGER_PUBLIC.md`, `checks.csv`, LaTeX diagnostics, `physstyle` figures and `CHECK_REPORT` fit together.

## Commands

```bash
# 1. Check public ledger boundaries, references and checks.csv gate status
python -I skills/science-ledger/scripts/ledger_check.py \
  examples/heat_demo/LEDGER_PUBLIC.md \
  --checks examples/heat_demo/checks.csv

# 2. Run LaTeX source diagnostics on the sample draft and supplement
python -I skills/paper-editor/scripts/prose_diag.py \
  examples/heat_demo/main_before.tex \
  --supp examples/heat_demo/supp.tex

# 3. Check the bundled JFM-style SVG output (stdlib only)
python -I skills/paper-figure/scripts/check_delivery.py \
  examples/heat_demo/fig_amplification.svg \
  --width-mm 134.96 --height-mm 56.0 --strict

# 4. Regenerate the SVG and run ps.lint (optional; requires matplotlib and numpy)
python examples/heat_demo/plot_amplification.py
```

## Files in this folder

- `LEDGER_PUBLIC.md` and `checks.csv`: a minimal multi-claim ledger covering stability (`C1`), the Nyquist counterexample on even periodic grids (`C2`), numerical runs (`C3`), and the sharp threshold implication (`I1`).
- `main_before.tex` and `supp.tex`: a short draft with five deliberate issues for `prose_diag.py` to flag—mixed voice in the Introduction, a dangling participle, `$r$` reused across main text and appendix, a hard-coded `Figure 1`, and a supplement reference to `figure 2 of the main paper` when only one figure exists.
- `plot_amplification.py` and `fig_amplification.svg`: a reproducible JFM-width figure (`134.96 x 56.0 mm`) that passes `ps.lint` and `check_delivery.py --strict`.
- `CHECK_REPORT_sample.md`: an example `paper-editor` fidelity report written against `main_before.tex` and `LEDGER_PUBLIC.md`.
