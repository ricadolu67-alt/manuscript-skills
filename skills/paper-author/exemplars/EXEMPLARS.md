# Optional writing exemplars (BYO-Exemplar workflow)

Exemplars teach **register**: how strong papers in your target venue open a question, state a quantitative answer, explain the key mechanism, and frame limitations. They supply **no scientific content** for a new manuscript; all scientific claims come strictly from `LEDGER_PUBLIC.md`.

No third-party papers or redistributed texts are bundled with this repository. Public availability alone is not redistribution permission.

## Building your own local exemplar set

1. Place 2–3 papers that **you lawfully hold** and genuinely admire in your target venue into `skills/paper-author/exemplars/local/` (this directory is ignored by `.gitignore` so private files are never committed).
2. Read only **three high-leverage passages** per paper rather than dumping full PDFs into context:
   - End of the Introduction (how the question narrows and the main result is introduced);
   - One main theorem or key result together with its plain-language explanation paragraph;
   - The Discussion's assumptions, applicability range, or open-questions paragraph.
3. Record a short private **Register Card** in `skills/paper-author/exemplars/EXEMPLARS.local.md` (also gitignored) capturing structural and rhetorical moves only—never copy distinctive wording, sentence skeletons, formulas or figures.

### Register Card template (for `EXEMPLARS.local.md`)

```markdown
### E1. <Short identifier & venue>
- Passages read: <section/page numbers actually read>
- Opening move: <how the paper narrows to a concrete question or broken baseline>
- Result & mechanism: <how quantitative rates/objects are stated and explained in words>
- Prior work & limitations: <how precedents are compared and how validity ranges are framed>
- Local takeaway: <one register habit to emulate without copying wording>
```

### What strong exemplars consistently avoid

- Restating formal theorem hypotheses inside the abstract.
- Ending paragraphs with defensive caveats ("This does not imply…").
- Introducing coined terms or dense symbols without an immediate gloss.
- Padding transitions with workflow or process filler.

## When no exemplar is available

Proceed directly with [native_criteria.md](../references/native_criteria.md) and [defensive_vs_native.md](../references/defensive_vs_native.md). Do not block drafting, invent a reading history, or imitate a remembered paper from memory.
