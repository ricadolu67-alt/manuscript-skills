# Writing criteria: scientific invariants and editorial judgement

This file is the single source for the prose criteria shared by `paper-author` and `paper-editor`. Scientific constraints are mandatory; prose and layout diagnostics exist to serve the actual reader and task. These are editorial criteria, not measured benchmarks across disciplines.

Rules come in three tiers:
- **Tier A** protects scientific truth and attribution.
- **Tier B** removes repetitive qualifiers and workflow traces that distract from supported findings.
- **Tier C** provides optional diagnostics: signals to reread and judge in context.

Tiers A and B bind. Tier C never acts as an automatic failure gate; adjust the text only when the change genuinely helps the reader.

## The two readers

For full-paper openings, aim to serve both readers through layering rather than trading one for the other:
- **The stranger:** can follow the question, why it matters, and the main finding without stumbling over undefined notation.
- **The expert:** can locate each substantive claim, its exact quantitative form, and where it is established.

## Tier A: scientific fidelity (must hold)

1. **Strength matches the ledger.** Preserve assertion strength, quantifiers, parameter ranges and numbers. No overreach (dropped regimes, conditional results presented as theorems) and no under-claiming (`Θ` weakened to an upper bound, `we prove` softened to `suggests`).
2. **Conditions stay intact.** Formal statements carry their full `truth_conditions`. Abstracts and introductions retain each claim's `reader_condition` wherever omission would alter interpretation. Combine conditions only when their full meaning survives.
3. **In-scope coverage.** A complete manuscript covers all in-scope `DECISIVE` claims and P4 implications with exact statements and identifiable support; local edits cover the requested subset and direct dependencies.
4. **Exact objects and symbols.** Define symbols and central objects before relying on them. Keep **one symbol for one meaning** across the main text and appendices; a loose paraphrase must not alter the mathematical or physical object.
5. **Evidence-appropriate precision.** Match displayed digits and uncertainty to the method. Preserve exact symbolic constants where they matter; use readable rounding without altering signs, thresholds or claimed accuracy.
6. **Supported attribution and comparisons.** Limit novelty and prior-work comparisons to what `LEDGER_PUBLIC.md` supports. Paraphrases of cited work must be no stronger than the source. An unresolved comparison cannot become a broad novelty claim by deleting its caveat; narrow the claim or request a ledger update.

## Tier B: clarity and non-defensive prose (must hold)

1. **No empty disclaimers about prior work.** Do not write that a comparison is incomplete or that no priority is claimed. Describe checked precedents accurately; route unsupported novelty claims back to `science-ledger`.
2. **No workflow traces in scientific prose.** Keep ledger names, approval status, handoff notes and raw check logs out of the manuscript, captions and figure text. Necessary methods, reproducibility details and authorized data/code references belong where the paper or venue requires them.
3. **No ledger shorthand.** Rewrite claim titles and fence phrases as the scientific objects they name. `do_not_say` is a scope boundary, never text to paste into the manuscript.
4. **No empty filler sentences.** Replace generic summaries ("These results highlight…") and truisms with concrete consequences, mechanisms or comparisons; keep transitions only when they carry a real inferential link.
5. **State material caveats once, positively, at the point of use.** Avoid repeating the same disclaimer across adjacent paragraphs, while keeping a concise restriction wherever an independently read abstract, caption or formal statement needs it.

[defensive_vs_native.md](defensive_vs_native.md) illustrates Tier B decisions with invented teaching examples and the three-question qualifier test.

## Tier C: optional diagnostics (judge in context)

- **Opening:** let the material lead—open problem, concrete surprise, counterexample, broken symmetry/null result, observation or engineering tradeoff. Never open with an answer whose key terms are undefined.
- **Layering:** bring the main finding forward early and make its exact statement easy to locate (a main-results passage or comparison table helps when there are several results, though neither is universally required).
- **Vocabulary:** introduce words before dense notation and gloss coined terms on first use. Symbol and coined-term counts are prompts to reread, not hard thresholds.
- **Conditions in summaries:** reduce clause stacking by grouping compatible assumptions or pointing cleanly to a formal statement; never replace an essential restriction with a vague placeholder.
- **Numbers:** prefer exact symbolic forms when they carry the insight; otherwise choose precision justified by the method alongside the setup each number needs.
- **Structure:** abstract length, sentence count, number of contributions and proof placement depend on the venue and paper. A talk outline guides order without binding every local edit.
- **Compression:** unpack stacked attribute lists, noun piles, repeated tics and premature construction details (grid sizes, round allocations, budget formulas) when they interrupt the main argument.
- **Sentence flow and voice:** split semicolon chains when their logical relation is obscured; keep useful technical lists. Choose either first person (`we`) or impersonal prose (`This paper constructs…`) and keep **one consistent voice within each section**. Give dangling participles (`Integrating, the bound follows`) a clear grammatical subject.
- **Contrast and stakes:** keep contrasts that clarify a real expectation, mechanism or scope boundary, and remove corrections of imagined misunderstandings. Readers need clear stakes rather than artificially inflated connective counts.
- **Captions:** name plotted objects, parameters required to interpret the figure, and material distinctions (exact versus averaged model, rigorous versus numerical evidence). Caption length is a readability diagnostic, not a rigid word ceiling.
- **One job per paragraph:** a dense citation list supporting one claim is normal; a paragraph turns into a catalogue when each source gets its own clause and the paragraph tries to do two separate jobs. Split by inferential job, and present prior work in logical or chronological order with authors as subjects.
- **Notation hygiene:** inspect any letter defined for two distinct objects across sections or appendices; rename the secondary use consistently across main text and linked supplements.
- **Figures and placement:** geometric or dynamical mechanisms often benefit from a figure of the computed object from the actual model; label schematics honestly and never invent computed data. Place figures near their first citation when layout permits.

When useful for LaTeX manuscripts, `scripts/prose_diag.py` provides heuristic signals for punctuation, voice consistency, dangling participles, repeated symbol definitions, caption lengths, float distances, declarations and cross-document references. Its printed ranges are prompts for human or editorial judgement, never acceptance thresholds or scientific checks.
