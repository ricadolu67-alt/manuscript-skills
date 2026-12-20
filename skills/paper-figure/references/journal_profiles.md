# Journal figure profiles

Select the target journal for each figure set once. Explicit user instructions, manuscript class dimensions and current official author guides always take priority over these working defaults.

| Target venue | Profile (`journal_style.py`) | Default font | Reference widths (mm) |
|---|---|---|---|
| JFM (`Journal of Fluid Mechanics`) | `jfm` (italic `(a)`) | serif | `jfm.text` = 134.96 |
| Physics of Fluids | `pof` | serif | manuscript width |
| PRL, PRE, PRF (APS) | `prl` | serif | `prl.col` = 86.0, `prl.page` = 178.0 |
| JSV, JNNFM, IJMF (Elsevier) | `elsevier` | serif | `elsevier.single` = 90.0, `elsevier.onehalf` = 140.0, `elsevier.full` = 190.0 |
| ARMA, Nonlinearity | `math` | serif | manuscript width |
| SPE Journal, WRR | `engineering` | sans (Arial) | manuscript width |
| Nature / Science / Cell | `nature` | sans | `nature.col` = 89.0, `nature.full` = 183.0 |
| Generic / unspecified physics or math | `physics` | serif | manuscript width |

Resolve a journal name or acronym via:

```bash
python -I scripts/journal_style.py "Journal of Fluid Mechanics"
```

Pass `--style <profile>` when overriding routing explicitly. When `widths_mm` is empty, measure the manuscript template or use the user's explicit width—never silently transplant JFM's width into another journal.

## Matplotlib workflow (`scripts/physstyle.py`)

```python
from pathlib import Path
import sys
import matplotlib as mpl

sys.path.insert(0, str(Path("skills/paper-figure/scripts").resolve()))
import physstyle as ps

with mpl.rc_context():
    ps.apply("JFM")                     # substitute resolved journal or profile
    fig = ps.figure("jfm.text", 63.0)   # exact printed width and height in mm
    ax = ps.axes_mm(fig, 14, 11, 116, 45)
    # Plot real supplied data here.
    ps.panel_label(ax, "a")
    findings = ps.lint(fig, target="jfm.text")
    ps.save(fig, "figures/fig1", formats=("pdf", "svg", "png"))
```

### Visual defaults (physics, fluids, applied math, engineering)

- **Typography & strokes:** serif Times/STIX at 8–9 pt (`engineering` / `nature` default to sans-serif Arial/Helvetica), secondary tick/legend labels at least 7.5 pt, ordinary frame and curve strokes at least 0.5 pt.
- **Frames & ticks:** closed four-sided frames with inward major and minor ticks on all four sides (`physstyle` route); no background grid unless required for reading values.
- **Color restraint:** black for default/baseline ink; red (`#D7191C`) and blue (`#0B4FA8`) for the primary comparison; greys and line styles/markers before adding a third hue. Preserve perceptual scalar colormaps (`viridis`, diverging, cyclic) and label every colorbar with quantity and units.
- **In-panel discipline:** short mathematical tags only (`n = 2`, symbols, values); explanatory sentences and proof qualifications go into the caption, never inside panels.
- **Export hygiene:** exact canvas size (`bbox_inches=None`), Type 42 embedded fonts in PDF, editable `<text>` nodes in SVG (`svg.fonttype='none'`), 600 dpi PNG/TIFF, and stripped tool metadata.

## Equivalent R contract

When working in an existing R project, apply the same physical contract: `theme_bw(base_size = 8.5, base_family = "serif")` (or `"Arial"` for engineering), `panel.grid = element_blank()`, closed black `panel.border`, negative (inward) tick lengths, exact physical device dimensions in mm, editable vector text, and visual inspection of the rendered files.
