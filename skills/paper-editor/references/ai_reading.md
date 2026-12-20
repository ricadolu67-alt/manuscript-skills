# "Does this read like AI?" (AI_READ)

Look for **missing writing decisions**, not keyword scores. Apply diagnostics only to the requested scope; examples and counts are prompts to inspect, not automatic verdicts. Give locations and concrete fixes, listing repeated patterns once with all locations.

| Symptom | What it looks like | Fix |
|---|---|---|
| One claim per sentence | Short declaratives in a row with no `because`, `so` or `but` linking them | Merge into a paragraph that reasons |
| Defensive repetition | Same qualifier repeated across paragraphs; endings like "this does not imply …" | State once, positively, where the object is defined; cut duplicates |
| Generic endings | "These results highlight the importance of …", "Together, X, Y and Z determine …" | Replace with one concrete consequence, or delete |
| Templated structure | Every section follows definition → theorem → remark → transition; every paragraph ends with a summary | Follow the reasoning; drop summaries that do not advance it |
| No authorial judgement | Results listed flat without signaling which matters most or what overturns expectation | Rank findings and explain why in the introduction and discussion |
| Broken narrative | Paragraph openings fail to pick up the previous question; sections joined by "Next, we …" | Open each paragraph with the question the reader is now asking |
| Inflated vocabulary | "leverage", "crucially", "notably", "a comprehensive framework" | Use a concrete verb and concrete object, or delete |
| Process traces | Mentions of ledgers, drafts, checks, handoffs or tools | Delete; the text discusses the research only |
| Tic phrases & structural tics | Patterns from [tic_list.md](tic_list.md) recurring without technical need | Reread in context; apply the fix where clarity improves |
| Mixed voice / dangling participles | Switching between `we` and `it is shown` inside one section; "Integrating, the bound follows" | Keep one voice per section; give participles a clear subject |
| Catalogue paragraphs | A paragraph giving each cited paper its own clause while doing two separate jobs | Split by inferential job; order prior work chronologically or logically |
| Compression | Stacked attribute lists, noun piles, undefined anthropomorphic shorthand | Unpack into clear clauses |
| Symbols before the picture | Dense notation introduced before the reader knows what it measures | Explain in words first; define each symbol exactly before use |
| Thin prior work | Theorem numbers listed without competing bounds or regimes | Name authors, state their bound/result, state the exact supported change |
| Qualitative main results | Headline findings paraphrased without key quantitative formulas | Supply the key formula when it helps explain or check the claim |
| Spurious precision | 8–12 significant figures in prose where a symbolic form or justified rounding fits | Match displayed precision to the method; put full precision in tables |
| Priority disclaimers | "no priority is claimed", "the comparison remains incomplete" | Replace empty disclaimers with accurate comparisons; narrow or route unsupported claims |
| Construction detail up front | Grid sizes, round allocations or budget formulas cluttering the introduction | Move into the theorem, methods or proof |

## Report

1. **Overall judgement** (2–3 sentences): what pulls the reader's attention away from the findings.
2. **Issue list:** symptom, locations, fix, with the three highest-impact patterns first.
3. **One sample rewrite:** the single paragraph where problems are densest, rewritten for comparison.

No "AI probability" and no numeric score.
