# Teaching Example: 1D Explicit Heat-Equation Stability

This folder holds a self-contained textbook example (von Neumann stability of the 1D forward-time central-space scheme for the heat equation). It is not original research; it lets you run all bundled checks locally and see how the ledger, prose diagnostics, literature matrix, numeric verification, figure QA and review report fit together.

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

# 4. Audit the literature evidence matrix with independent reading inventory (stdlib only)
python -I skills/paper-literature/scripts/audit_matrix.py \
  examples/heat_demo/literature_matrix.csv \
  --claims C1 C2 \
  --inventory examples/heat_demo/reading_inventory.csv

# 5. Run exact decimal scalar verification with summary coverage check (stdlib only)
python -I skills/paper-verifier/scripts/compare_values.py \
  --summary --require-complete examples/heat_demo/numeric_checks.json

# 6. Run conservative decimal interval-bound checks (stdlib only)
python -I skills/paper-verifier/scripts/check_bounds.py \
  examples/heat_demo/bounds_checks.json

# 7. Regenerate the JFM SVG and run ps.lint (optional; requires matplotlib and numpy)
python examples/heat_demo/plot_amplification.py
```

## Files in this folder

- `LEDGER_PUBLIC.md` and `checks.csv`: a minimal multi-claim ledger covering stability (`C1`), the Nyquist counterexample on even periodic grids (`C2`), numerical runs (`C3`), and the sharp threshold implication (`I1`).
- `main_before.tex` and `supp.tex`: a short draft with five deliberate issues for `prose_diag.py` to flag—mixed voice in the Introduction, a dangling participle, `$r$` reused across main text and appendix, a hard-coded `Figure 1`, and a supplement reference to `figure 2 of the main paper` when only one figure exists.
- `plot_amplification.py` and `fig_amplification.svg`: a reproducible JFM-width figure (`134.96 x 56.0 mm`) with fixed `svg.hashsalt` that passes `ps.lint` and `check_delivery.py --strict`.
- `literature_matrix.csv` and `reading_inventory.csv` link two claims to the simulated source below and demonstrate `--inventory` per-version verification. Resolve `source` relative to the CSV and match `locator` to a section heading.
- `numeric_checks.json` compares two slightly perturbed Nyquist factors with their exact reference values; `bounds_checks.json` demonstrates conservative decimal rounding-interval checks (`check_bounds.py`) for both the odd-grid stable counterexample ($N=3, r=0.6$) and the even-grid Nyquist blow-up ($r=0.52$).
- `CHECK_REPORT_sample.md`: an example `paper-editor` fidelity report written against `main_before.tex` and `LEDGER_PUBLIC.md`.

## Simulated source for the literature matrix

`DEMO-FTCS` (version `demo-1.0`) is a worked example for practicing evidence tracking. The `SECTION` and `COVERS` labels apply only to the two derivations here. They give no information about the coverage of published literature.

### A. Stability bound

On a uniform periodic grid, let $r=\alpha\Delta t/\Delta x^2$ with constant $\alpha>0$. The one-dimensional FTCS update is

$$
u_j^{n+1}=u_j^n+r(u_{j+1}^n-2u_j^n+u_{j-1}^n).
$$

Substituting a Fourier mode $e^{ij\theta}$ gives the multiplier
$G(\theta)=1+r(e^{i\theta}-2+e^{-i\theta})=1-4r\sin^2(\theta/2)$.
For $0<r\le 1/2$, every multiplier lies in $[-1,1]$. By Parseval's identity the discrete $L^2$ norm cannot increase in a time step.

### B. Nyquist counterexample

With an even number of periodic grid points, the initial mode $u_j^0=(-1)^j$ has $\theta=\pi$. The same update gives $G(\pi)=1-4r$. For $r>1/2$, this is less than $-1$, so the amplitude after $n$ steps is $|1-4r|^n$ and grows exponentially.
