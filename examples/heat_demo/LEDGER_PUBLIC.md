# LEDGER_PUBLIC — 1D Explicit Euler Heat-Equation Stability (Teaching Demo)

This is a textbook teaching artifact demonstrating multi-claim ledgers, shared settings, rescoping and contract checks. It does not represent original research or submission approval.

- ledger_version: demo-1.0
- source_versions: textbook-von-neumann-1d
- date: 2026-12-20

## P1 Core contribution

- core_contribution: For the 1D periodic explicit-Euler finite-difference discretization of the heat equation, L2 stability holds for all grid sizes when r <= 1/2, and on even periodic grids (or uniformly across all grid sizes N) r <= 1/2 is both sufficient and necessary.
- reader_change: Replacing a vague "sufficiently small time step" rule with the exact threshold r <= 1/2 separates stable damping from oscillatory blow-up at the Nyquist mode.

## P2 Shared setting

- S1: 1D heat equation u_t = alpha u_xx on a periodic spatial grid with uniform spacing dx > 0, constant diffusivity alpha > 0, and time step dt > 0.
- S2: Forward-time central-space (FTCS) update u_j^{n+1} = u_j^n + r (u_{j+1}^n - 2 u_j^n + u_{j-1}^n) with dimensionless mesh ratio r = alpha dt / dx^2.

## P3 Claims

### C1 Stability under the half-step threshold

- role: DECISIVE
- statement: Under S1 and S2, if 0 < r <= 1/2, then every discrete Fourier mode satisfies |G(k)| <= 1, so the discrete L2 norm is non-increasing in time.
- basis: THEOREM
- assertion: ESTABLISHED
- truth_conditions: S1; S2; 0 < r <= 1/2.
- reader_condition: on a uniform periodic grid with constant diffusivity
- evidence: Von Neumann amplification factor G(k) = 1 - 4 r sin^2(k dx / 2) lies in [-1, 1] for all real wavenumbers k when 0 < r <= 1/2.
- prior_work: Classical von Neumann stability analysis; used here solely as a teaching example.
- do_not_say: The explicit FTCS scheme is unconditionally stable for all time steps.
- plain_reading: Keeping the mesh ratio at or below one-half guarantees that the explicit scheme never amplifies grid energy.
- mechanism: Each spatial Fourier mode is multiplied by 1 - 4 r sin^2(k dx / 2), which stays between -1 and 1 precisely until 4 r exceeds 2.
- surprise: none
- story_role: setup

### C2 Nyquist blow-up above the threshold

- role: DECISIVE
- statement: Under S1 and S2, whenever r > 1/2, the Nyquist mode u_j^0 = (-1)^j satisfies |u_j^n| = |1 - 4 r|^n -> infinity exponentially as n -> infinity.
- basis: THEOREM
- assertion: ESTABLISHED
- truth_conditions: S1; S2; r > 1/2; even number of grid points supporting the Nyquist mode.
- reader_condition: for even periodic grids admitting the alternating Nyquist mode
- evidence: Direct substitution of u_j^n = (1 - 4 r)^n (-1)^j into S2 gives |1 - 4 r| > 1 for all r > 1/2.
- prior_work: Classical von Neumann counterexample; textbook result.
- do_not_say: Instability occurs only asymptotically for very large r.
- rescope_note: Restricted from arbitrary grids to even periodic grids so the exact alternating mode is represented cleanly.
- plain_reading: Exceeding r = 1/2 by any fixed amount causes alternating grid oscillations to grow exponentially.
- mechanism: At the shortest resolved wavelength, the discrete Laplacian achieves its maximal factor of 4, pushing the amplification factor below -1.
- surprise: Even r = 0.51 triggers exponential blow-up rather than slow drift.
- story_role: payoff

### C3 Numerical verification on tested grids

- role: SUPPORTING
- statement: On tested grids N in {32, 64, 128} over 200 steps, numerical L2 norms decay monotonically at r = 0.49 and exceed 10^4 at r = 0.52.
- basis: NUMERICAL
- assertion: NUMERICAL
- truth_conditions: S1; S2; N in {32, 64, 128}; n <= 200; initial condition combining low and Nyquist modes.
- reader_condition: across the tested grid sizes N in {32, 64, 128}
- evidence: Synthetic teaching benchmark (illustrative numbers only).
- prior_work: Textbook finite-difference demonstration.
- do_not_say: Numerical runs prove stability for all nonlinear diffusion equations.
- plain_reading: Direct simulations confirm sharp transition between r = 0.49 and r = 0.52.
- mechanism: Finite-precision runs excite the Nyquist mode immediately above threshold.
- surprise: none
- story_role: aside

## P4 Implications and comparisons

### I1 Sharp stability threshold

- statement: Combining C1 and C2 establishes that r <= 1/2 is both sufficient and necessary for discrete L2 stability of the 1D periodic FTCS scheme.
- from: C1, C2
- regime: S1, S2 with even periodic grids
- why_it_matters: Any explicit time-stepping budget scales quadratically with spatial resolution (dt = O(dx^2)).

## P5 Relations that fix the order of presentation

- Introduce S1 and S2 before C1; present C1 and C2 before deriving I1; place C3 as numerical illustration after I1.

## P6 Open problems

- Extending the exact threshold analysis to spatially varying nonlinear diffusivity alpha(u) is outside this linear teaching demo.
