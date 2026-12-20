# Two-sided fidelity check (CHECK)

Compare the requested text with the current `LEDGER_PUBLIC.md`: preserve its strongest supported claims, evidence types and truth-changing conditions. State the checked scope. For local revisions, inspect changed claims and affected dependencies while reusing valid checks elsewhere.

## Step 1: map assertions to the ledger

Map scientific assertions in scope (theorems, propositions, corollaries and result statements in the abstract, introduction or discussion) to ledger IDs (`C#`, `I#`, `S#`) or flag them as "not in ledger". Keep the working map internal; report only concrete issues.

## Step 2: binding checks (Tiers A and B of native_criteria.md)

| # | Check | What failure looks like | Route |
|---|---|---|---|
| 1 | Overreach | An assertion not in the ledger, or stronger than its `statement` (wider quantifier, dropped regime, `CONDITIONAL` written as a theorem) | Wording error → `FIX`. Genuinely new or unsupported result → `RETURN_TO_LEDGER` |
| 2 | Under-claim & coverage | A `DECISIVE` claim or P4 implication missing or weakened (`Θ` stated as an upper bound, `we prove` softened to `suggests`) | Wording → `FIX`. Missing or misplaced content → `RETURN_TO_AUTHOR` |
| 3 | Conditions | Formal statements missing `truth_conditions`; summaries missing `reader_condition` or carrying redundant extra hypotheses already stated in theorems | `FIX` (or `RETURN_TO_LEDGER` if the condition set itself is incomplete) |
| 4 | Consistency & notation | Abstract, introduction, theorems, figures and ledger disagree on objects, signs, exponents, constants or regimes; or **one symbol is defined for two distinct objects** across main text and appendices | `FIX` (rename secondary symbol everywhere, including linked supplements). Unresolvable conflict → `RETURN_TO_LEDGER` |
| 5 | Attribution | A named example or result of other authors lacks a citation, or a paraphrase of prior work is stronger than the source recorded in the ledger ("may admit" turned into "arises") | Missing known citation → `FIX`; unrecorded source claim → `RETURN_TO_LEDGER` |
| 6 | Defensive prose & process traces | Qualifying sentences failing the three-question test in `defensive_vs_native.md`; ledger names, approval status, check logs or literal `do_not_say` lines appearing in manuscript prose, comments or captions; empty priority disclaimers | `FIX` |
| 7 | Cross-document references | Renumbered figures, tables, equations or sections leaving stale typed numbers in the main paper or supplied supplement | `FIX` after confirming actual labels |
| 8 | Review carry-forward | Applicable I7 items marked `OPEN` or `ADOPTED` still unaddressed in the text | Route by content |

## Step 3: optional diagnostics (Tier C, non-binding)

Report stylistic diagnostics (semicolon chains, voice mixing, dangling participles, caption lengths, float distances, tic repetition) only when they genuinely affect the reader in this text. Never issue a `FIX` solely for exceeding a heuristic number.

For LaTeX manuscripts, `python -I scripts/prose_diag.py MAIN.tex [--supp SUPP.tex]` provides optional source-level diagnostics; do not treat its output as rendered layout verification or a scientific verdict.

## Step 4: venue rules (pre-submission only)

When pre-submission formatting is in scope, check template, page limit, anonymization and required disclosure statements (funding, competing interests, data/code availability, AI use, author identifiers) against the official current author guide only. Report each requirement at the strength the guide states (compulsory versus recommended); never assume an omitted statement in a published paper makes it optional, and never invent or confirm disclosures on the authors' behalf. Unverified rules stay `not checked`.

## Report format

```text
Scope: <full manuscript / sections checked; ledger_version>
Verdict: PASS / FIX / RETURN_TO_AUTHOR / RETURN_TO_LEDGER   (most severe content route)
Environment: OK / ENV — one line, only for compile, font or toolchain problems

Issues (by impact)
E1 [check #] location (file:line) — problem — minimal fix — route

Diagnostics (not binding, optional)
D1 location — what was seen — changed / left, with reason

Not checked: (only what was genuinely not checked, and why)
```

`PASS` applies strictly to the checked scope and cannot be issued while any required check for that scope remains unresolved. It is not independent scientific acceptance or submission authorization.
