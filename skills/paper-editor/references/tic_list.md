# Repetition and vocabulary diagnostics

These are qualitative editorial prompts, not a word-frequency dataset, validated detector or disciplinary benchmark. No universal frequency ceilings are prescribed. Technical terms and formal statements always take priority over stylistic preferences.

## Phrase patterns to inspect

| Pattern to inspect | Question | Possible edit |
|---|---|---|
| admissible, legal, allowed | Is the technical distinction needed here? | Define the class once and refer to it plainly. |
| explicit, precise, exact | Does the modifier change a checkable claim? | Give the constant or relation, or remove the empty emphasis. |
| baseline, budget, envelope | Has the underlying quantity been defined? | Name or gloss the quantity at first use. |
| rather than, does not imply | Does this contrast prevent a real misreading? | Keep a substantive contrast; remove repeated self-protection. |
| stated range, specified conditions | Can the reader locate the actual condition? | Name the condition or point directly to its definition. |
| retained, saturation, onset | Is this ordinary prose or a necessary term of art? | Use a plain description when it preserves meaning. |

## Structural tics

- **"X, not Y"** tacked onto a statement that already says X unambiguously. Keep it only when a peer would genuinely misread X as Y.
- **Semicolon chains** of three or more clauses in running prose where separate sentences make the reasoning clearer.
- **One sentence per claim**, three or more in a row, with no causal or inferential link (`because`, `so`, `but`).
- **A paragraph ending in a caveat** ("This does not imply …", "No … is claimed") that was already settled where the object was defined.
- **Symmetric pairs** used as filler ("The upper bound … ; the lower bound …") without stating the comparison or matching regime.
- **Consecutive sentences opening identically** ("This lets us …", "This gives …").
- **A generic closing sentence** in an abstract or section ("Together, these results highlight …").

Inspect every match in context (`scripts/prose_diag.py` can help locate candidates in LaTeX source). Change a passage only when the edit improves reasoning or prevents a misreading; never substitute a synonym merely to lower a count or delete a truth-changing condition.
