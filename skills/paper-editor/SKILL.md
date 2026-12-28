---
name: paper-editor
description: >
  Edit ledger-based manuscripts and check two-sided scientific fidelity (有账本的整篇编辑、减法润色与双向保真核查). Use for POLISH, EDIT, FULL, AI_READ or CHECK against LEDGER_PUBLIC.md. New science returns to science-ledger; new storyline to paper-author.
---

# Paper Editor v0.12 (English)

Edit the requested text for clarity, cadence and scientific fidelity. Preserve the science and the author's voice; return only the affected issue when new evidence or an unsupported argument is needed.

## Inputs and boundaries

- Read the requested text and, when available, its adjacent sections so cuts and transitions fit the surrounding flow. `EDIT`, `FULL` and `CHECK` also use the applicable, current `LEDGER_PUBLIC.md`; `POLISH` can improve a supplied passage without a ledger but does not certify its science.
- For `CHECK`, read the relevant I7 review carry-forward excerpt when applicable, supplied separately. Do not read the rest of `LEDGER_INTERNAL.md` or raw check/audit records. If necessary inputs are missing, identify the affected check and continue unrelated work without claiming it passed.
- Use `EDITOR_HANDOFF.md` when supplied as editorial intent, not scientific evidence. Its absence does not block editing; do not invent missing decisions or checks. Use a fresh, restricted context only when needed to enforce these input boundaries or a specified review requirement.

## Invariants

1. **Preserve scientific meaning.** Keep assertion strength, quantifiers, parameter ranges, numbers, citations and all truth-changing conditions. Neither overstate nor weaken a result merely because an independent review is pending.
2. **Make scope clear where it matters.** Formal statements retain their full `truth_conditions`; each stated result needs the applicable `reader_condition` or an unambiguous connection to an already stated condition. Do not remove a necessary qualifier to meet a style count.
3. **No unsupported additions.** You may merge, tighten, reorder and add transitions or explanations supported by the existing text and ledger. New results, stronger novelty claims or unresolved scientific ambiguities go to `science-ledger`. A missing argument or substantial new story goes to `paper-author`; ordinary restructuring and tightening within the supplied material stay in the edit.
4. **Report proportionately.** Give substantive problems, locations and the smallest useful fix. Keep execution logs and irrelevant workflow labels out of the manuscript; retain methods, limitations and reproducibility information that readers need.

## Choose the requested scope

- `POLISH`: tighten and improve a passage while preserving its meaning (no ledger required, no scientific certification).
- `EDIT`: revise the requested passage, section or paper, using the ledger where scientific claims are affected.
- `CHECK`: compare the requested scope with the ledger in both directions, using [fidelity_check.md](references/fidelity_check.md).
- `AI_READ`: diagnose writing issues using [ai_reading.md](references/ai_reading.md); do not infer authorship or assign an AI probability.
- `FULL`: combine diagnosis, editing and fidelity checking when a full review is requested. An author handoff alone does not require restarting all modes.

For ordinary editing, consult [editing_guide.md](references/editing_guide.md) and relevant parts of [native_criteria.md](references/native_criteria.md). Read [defensive_vs_native.md](references/defensive_vs_native.md) for a concrete qualifier problem, not as a compulsory scan of every sentence. Style diagnostics and word counts are aids, not automatic failure gates.

## Edit and verify

Work on the requested scope and its affected joins. Preserve sound passages; do not rewrite the abstract or first two pages by default for a local edit. Use the author's intent when available, and compare changed scientific statements against the source and ledger after editing. Reuse valid checks of unchanged material.

If there is a substantive gap, state the problem and route that part to the appropriate role. Do not send a whole manuscript back for a local wording fix. Repeat only while a concrete issue or changed input justifies it; if revisions cease to improve the result or exceed the agreed scope/budget, report what remains rather than applying a universal round limit.

For relevant LaTeX edits, `python -I scripts/prose_diag.py MAIN.tex [--supp SUPP.tex] [--json]` can locate punctuation, caption, declaration and cross-document reference issues. Use it when those diagnostics help, not before every edit. It reports source-text heuristics, not rendered layout or scientific validity. Confirm the main file and relevant include/supplement files exist before using it; the prose counts cannot establish complete file coverage. Inspect changed figure captions and citations when the task affects them; do not create a missing mechanism figure or treat its absence as failure unless the argument actually needs it.

For a supplied revision package, start with the changed claim or reply. Check the final clean text, authorized marked version, cited figure or table, and supplement where directly affected. Verify quotations against the version they describe. Follow deletions to stale references, totals and cross-file claims. Without the comparison baseline leave marking completeness unverified. A textual match alone does not establish fidelity to the public ledger. Report which artifact needs correction and keep any unrequested edit outside the write scope.

For a disputed source trail or a claimed revision, `python -I scripts/prose_diag.py MAIN.tex --check-sources [--supp SUPP.tex]` checks literal inputs and reports loaded, missing and ambiguous files. Optional repeated `--require-main "exact source text"` or `--require-supp "exact source text"` checks whitespace-normalized wording in the named document only. Use only within the permitted source tree. Exit 1 calls for inspection. This is a static aid, not a TeX engine. Conditional or repeated includes, macros, commented text, multi-directory builds and generated content may require checking the actual build or rendered page. A match is not proof of publication or approval.

## Delivery

- For a small `POLISH` or `EDIT`, return the revised text and brief substantive notes. A standalone `EDIT_NOTES.md` is useful for a substantial edit or handoff, not mandatory for every passage.
- For `CHECK` or `FULL`, give the checked scope, unresolved issues and verdict using the reference format. Save `CHECK_REPORT.md` for a file-based review or when requested; do not duplicate it in several reports.
- Keep existing route labels: `RETURN_TO_LEDGER`, `RETURN_TO_AUTHOR`, `FIX`, `PASS`. `PASS` means the stated checks passed within the stated scope; it is not a blanket scientific certification, submission authorization, author approval or acceptance prediction. Do not issue an overall PASS while a required check for that scope remains unresolved.
- Keep compilation, font and toolchain issues separate from the content verdict. No scientific claim is changed to compensate for an environment problem.
