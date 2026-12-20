# Sample CHECK_REPORT (for `examples/heat_demo/main_before.tex`)

Scope: full teaching draft (`main_before.tex` + `supp.tex`); `ledger_version: demo-1.0`
Verdict: FIX
Environment: OK (source-level review; LaTeX build not executed)

## Issues (by impact)

- E1 [check 4 — Notation clash] `main_before.tex` (Introduction vs Appendix A) — `$r$` is defined as the dimensionless mesh ratio in the Introduction and redefined as the discrete residual norm in Appendix A — rename the appendix residual norm (for example, `$\rho_n$`) everywhere it appears — `FIX`
- E2 [check 2 — Under-claim] `main_before.tex` (Theorem 1 / Introduction) — states only sufficiency (`C1`) formally and omits the formal sharpness / necessity counterexample (`C2`, `I1`) and its `reader_condition` ("even periodic grids") — add the formal Nyquist instability statement for `r > 1/2` and state necessity (`I1`) — `FIX`
- E3 [check 7 — Cross-document reference] `supp.tex:4` — refers to "figure 2 of the main paper", but `main_before.tex` contains only 1 figure (`fig:amp`) — update to "figure 1 of the main paper" (or use cross-document labels) — `FIX`
- E4 [check 6 — Empty filler sentence] `main_before.tex:10` — "These results highlight the importance of choosing a small time step." adds no quantitative content — replace with the quadratic step-size consequence (`\Delta t = O(\Delta x^2)` from `I1`) or delete — `FIX`
- E5 [check 7 — Hard-coded number] `main_before.tex:9` — uses literal `Figure 1` instead of `Figure~\ref{fig:amp}` — replace with `\ref{fig:amp}` — `FIX`

## Diagnostics (not binding)

- D1 `main_before.tex` (Introduction) — mixed voice (`we` and `It is shown`) in the same section — standardize to one voice (`we`).
- D2 `main_before.tex:8` — possible dangling participle ("Discretizing the operator, the scheme exhibits…") — give the participle a subject ("Under this discretization, the scheme exhibits…").

## Not checked

- Compiled PDF layout and venue-specific template rules (outside this source-level demo).
