---
name: paper-author
description: >
  Draft or restructure manuscripts and sections from LEDGER_PUBLIC.md (整篇论文起草、论证重构、有账本的小节写作). Requires a public ledger; use science-ledger to create or bootstrap it. Scientific verification, finalized-paragraph polishing and submission correspondence belong to other skills.
---

# Paper Author v0.12.1 (English)

Write idiomatic scientific prose in the author's voice, as a colleague in the field would write for peers. Use the public ledger for the science. Let the reader's question shape the argument. Choose the detail that makes the finding intelligible and give it room. Preserve the draft's distinctive turns of phrase where they work.

## Inputs and scientific boundaries

- Required: `LEDGER_PUBLIC.md`; see [ledger_fields.md](references/ledger_fields.md). Read the relevant claims and their dependencies, plus the current draft, surrounding sections, figures and venue requirements as needed.
- Never read `LEDGER_INTERNAL.md`, check records or audit files, even if present. When input isolation is needed, use a context that has not already consumed them; renaming the role does not restore isolation.
- Match the ledger's assertion strength, conditions, quantifiers and numbers. Do not turn conditional, numerical or conjectured results into established ones, quietly weaken established results or use a background citation as evidence for a new result. A needed unsupported result is a ledger request, not manuscript content.
- In a complete manuscript, cover all in-scope `DECISIVE` claims and P4 implications. For a section task, cover only the requested claims and preserve its connections to the rest; do not force the entire ledger into that section.
- Formal statements carry all truth-changing conditions. Abstracts and introductions retain the `reader_condition` needed to avoid misreading; a style or length limit never justifies removing one. Ask for a ledger correction if those fields conflict with the stated result.
- `do_not_say` constrains scientific scope; do not print it as a generic disclaimer. Material limitations remain visible where they affect interpretation.

## Choose the task

- `DRAFT`: write the requested paper or sections from the ledger.
- `SECTION`: read and revise the relevant claims, local text, adjacent sections and direct dependencies only.
- `RESTRUCTURE`: reorganize the existing argument while preserving supported content.

For finalized wording-only changes, use `paper-editor` (`POLISH` mode). Scientific changes return to `science-ledger`; do not start a scientific re-audit merely because a valid ledger is available.

## Working method

1. Identify the question, main answer, why it holds and what it changes. Read P1/P4 and the relevant claim fields; read the full decisive set for full-paper work, not every local edit. If a comparison or implication lacks support, route only that issue to the ledger.
2. For a new or substantially restructured story, a short talk outline can clarify the argument. Use `TALK_NOTE.md` if a durable outline helps; do not require it before a local edit or every LaTeX change. Compare candidate openings only when the choice is unresolved. Existing useful narrative decisions can be reused.
3. Follow P5 for dependencies. Build the argument around the observation, comparison or proof step that changes what the reader understands. Explain why the control matters and where the inference stops. Keep necessary conditions with the claim. Where a synonym would change the claim, keep the term from the definition or formal statement and write freely around it. Define unfamiliar terms on first use and keep notation consistent.
4. Consult [native_criteria.md](references/native_criteria.md), the relevant paper/section fragments and [conditions.md](fragments/conditions.md) as needed. Use [defensive_vs_native.md](references/defensive_vs_native.md) for recurring defensive prose. [Exemplars](exemplars/EXEMPLARS.md) are optional register references when they help; missing copies do not block writing.
5. Read the passage in place, with the surrounding text and relevant captions. Draw attention to the feature that carries the evidence. Trust what the reader already knows, recalling a definition or value when it helps them follow the argument. Give standalone passages the context they need. If a question draws the reader in, answer it while it is fresh. Read for cadence. For a full paper, finish the abstract once the argument is stable.
6. Compare the changed text against the relevant ledger claims, checking both overreach and under-claiming. For a complete manuscript, confirm coverage of its decisive claims and P4 implications. Record substantive omissions or conflicts, not a checklist for every style preference. For a LaTeX review where count-based diagnostics would help, optionally run `python -I scripts/prose_diag.py MAIN.tex [--supp SUPP.tex] [--json]`; see [the script](scripts/prose_diag.py). Its heuristics and printed reference ranges are prompts for judgement, not acceptance thresholds or scientific checks. It reads the specified files and their includes; confirm relevant inputs exist, because prose counts do not establish inclusion.

### When results depend on one another

As you write, ask whether the relevant claims can hold together. Check the simplest consequence of the definitions against each group, including controls. On the same observations, a nested event cannot gain hits. Smaller extent alone need not imply inclusion. Check what actually changed, including sampling, denominators and units. Where pertinent, test a balance with its sources and losses, a bound, dimensions or a limiting case. Respect rounding and uncertainty.

If a necessary relation fails, withhold only the affected claim and dependent inferences. Give the author the conflicting values, reason and smallest clarification needed. If a premise is missing, name it and explain the concern conditionally. Keep supported observations. Never guess a correction. Resolve stale prose from the public ledger and flag affected uses outside scope, including abstract, captions and supplement. Keep record discrepancies in the author note. Do not turn them into open scientific questions. A compatible result needs no warning.

For a disputed source trail or a claimed revision, `python -I scripts/prose_diag.py MAIN.tex --check-sources [--supp SUPP.tex]` checks literal inputs and reports loaded, missing and ambiguous files. Optional repeated `--require-main "exact source text"` or `--require-supp "exact source text"` checks whitespace-normalized wording in the named document only. Use only within the permitted source tree. Exit 1 calls for inspection. This is a static aid, not a TeX engine. Conditional or repeated includes, macros, commented text, multi-directory builds and generated content may require checking the actual build or rendered page. A match is not proof of publication or approval.

## Delivery

- Deliver the requested manuscript or section in the requested format, with a concise account of substantive changes and unresolved ledger requests.
- Include relevant figure captions and, where a needed figure remains unmade, a brief stating the actual-model object, panels, parameters, source data, first citation and intended distinction. Distinguish models, evidence and illustrations. Never invent a computed object or launch unrequested computation. Reuse existing figure plans; do not require a separate plan for a text-only task. Figure generation uses `paper-figure` when within the task scope.
- Keep the ledger version traceable in an existing note or brief delivery note. Use `AUTHOR_NOTES.md` when durable decisions, unresolved requests or a substantial rewrite warrant it; a new coverage table is not required when the text and existing references already make coverage clear.
- Create or update `TALK_NOTE.md` only when it was used and remains useful. Provide `EDITOR_HANDOFF.md` when a separate editor needs editorial decisions that are not evident from the draft. It may state the chosen opening, ordering and substantive tradeoffs; do not invent a missing talk-note sequence or log every stylistic deviation.
- The editor-facing handoff supplies editorial intent, not new science. Keep internal verification logs and raw ledger requests out of it; any known scientific gap affecting the draft must instead be reflected in the valid public ledger or the affected passage withheld pending correction.
- Reuse unchanged artifacts and retain only necessary differences. Do not generate the entire auxiliary file set for a local task, or add execution logs to editorial notes.
