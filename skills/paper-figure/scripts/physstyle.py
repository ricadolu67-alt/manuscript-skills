"""physstyle -- Matplotlib preset and live-canvas linter for physics, fluids, and applied-math journals.

Encodes recurring conventions of published physics, fluid-mechanics and applied-math
figures (JFM, PRL, PRE, PoF, J. Rheol., JSV, ARMA, SPE) in contrast to infographic-style
defaults:

  * a closed four-sided frame with inward major and minor ticks on all sides;
  * black for default/baseline ink, pure red/blue for the primary comparison,
    and greys or line styles before introducing a third hue;
  * short in-panel text only (symbols, values, "n = 2"); sentences go in the caption;
  * plain framed legends inside the axes; no titled or bold-headed legends;
  * exact printed millimeter canvases with stripped export metadata and editable vector text.

Usage:
    import physstyle as ps
    ps.apply('jfm')                         # or 'prl', 'elsevier', 'engineering', etc.
    fig = ps.figure('jfm.text', height_mm=60)
    ax = ps.axes_mm(fig, 12, 10, 50, 45)
    ...
    ps.panel_label(ax, 'a')
    for finding in ps.lint(fig, target='jfm.text'):
        print(finding)
    ps.save(fig, 'out/fig1')
"""
from __future__ import annotations

import colorsys
from dataclasses import dataclass
from pathlib import Path
import re
import sys

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from journal_style import WIDTHS_MM, resolve

import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler

MM = 1 / 25.4

# Colour roles: black is default ink; RED and BLUE are the two primary comparison colours.
K = 'black'
RED = '#D7191C'
BLUE = '#0B4FA8'
GREEN = '#1A8C3A'          # third series only when line style cannot separate it
GREY = '0.45'              # context curves (reference solutions, other branches)
GREY_LIGHT = '0.72'        # level sets, background contours
FILL = '0.88'              # single neutral fill (regions, lobes)
SERIES = [K, RED, BLUE, GREEN]
STYLES = ['-', '--', '-.', ':']
MARKERS = ['o', 's', '^', 'D']   # draw open with mfc='white'

_LABEL = {
    'jfm': ('({})', 'italic'),
    'prl': ('({})', 'normal'),
    'elsevier': ('({})', 'normal'),
}
_journal = 'jfm'


def apply(journal: str = 'jfm', font: str | None = None, base_pt: float = 8.5) -> None:
    """Install the Matplotlib preset. `base_pt` is the landed size of tick and legend text."""
    global _journal
    profile = resolve(journal.split('.')[0] if journal in WIDTHS_MM else journal, 'auto')
    _journal = profile['preset']
    if font is None:
        font = profile['font']
    serif = font == 'serif'
    mpl.rcParams.update({
        'font.family': 'serif' if serif else 'sans-serif',
        'font.serif': ['Times New Roman', 'STIXGeneral', 'DejaVu Serif'],
        'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
        'mathtext.fontset': 'stix' if serif else 'stixsans',
        'font.size': base_pt,
        'axes.labelsize': base_pt + 0.5,
        'xtick.labelsize': base_pt - 0.5,
        'ytick.labelsize': base_pt - 0.5,
        'legend.fontsize': base_pt - 0.5,
        'axes.titlesize': base_pt,
        'axes.spines.bottom': True,
        'axes.spines.left': True,
        'axes.spines.top': True,
        'axes.spines.right': True,
        'axes.linewidth': 0.5,
        'axes.edgecolor': K,
        'axes.grid': False,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'xtick.bottom': True,
        'ytick.left': True,
        'xtick.minor.visible': True,
        'ytick.minor.visible': True,
        'xtick.major.size': 3.0,
        'ytick.major.size': 3.0,
        'xtick.minor.size': 1.6,
        'ytick.minor.size': 1.6,
        'xtick.major.width': 0.5,
        'ytick.major.width': 0.5,
        'xtick.minor.width': 0.5,
        'ytick.minor.width': 0.5,
        'xtick.major.pad': 2.5,
        'ytick.major.pad': 2.5,
        'axes.labelpad': 2.0,
        'axes.prop_cycle': cycler(color=SERIES),
        'lines.linewidth': 0.9,
        'lines.markersize': 3.5,
        'lines.markeredgewidth': 0.6,
        'patch.linewidth': 0.5,
        'hatch.linewidth': 0.35,
        'legend.frameon': True,
        'legend.fancybox': False,
        'legend.framealpha': 1.0,
        'legend.edgecolor': K,
        'legend.borderpad': 0.35,
        'legend.labelspacing': 0.25,
        'legend.handlelength': 1.8,
        'legend.handletextpad': 0.5,
        'legend.borderaxespad': 0.5,
        'image.cmap': 'viridis',
        'axes.unicode_minus': True,
        'axes.formatter.use_mathtext': True,
        'savefig.bbox': None,
        'savefig.pad_inches': 0.0,
        'savefig.dpi': 600,
        'savefig.facecolor': 'white',
        'figure.facecolor': 'white',
        'pdf.fonttype': 42,
        'ps.fonttype': 42,
        'svg.fonttype': 'none',
    })


def width_mm(width) -> float:
    return float(WIDTHS_MM[width]) if isinstance(width, str) else float(width)


def figure(width='jfm.text', height_mm: float = 60.0):
    """Create a figure at its final printed size in mm. Place axes with axes_mm()."""
    return plt.figure(figsize=(width_mm(width) * MM, height_mm * MM))


def axes_mm(fig, x, y, w, h, **kw):
    """Place axes at (x, y, w, h) in mm from the lower-left corner of the figure."""
    W, H = fig.get_size_inches() / MM
    return fig.add_axes([x / W, y / H, w / W, h / H], **kw)


def panel_label(ax, letter: str, dx_mm: float = 0.0, dy_mm: float = 1.0):
    """Place '(a)' just above the top-left corner of the frame (italic for JFM)."""
    fmt, style = _LABEL.get(_journal, ('({})', 'normal'))
    fig = ax.figure
    W, H = fig.get_size_inches() / MM
    box = ax.get_position()
    return fig.text(
        box.x0 + dx_mm / W,
        box.y1 + dy_mm / H,
        fmt.format(letter),
        fontstyle=style,
        fontsize=mpl.rcParams['font.size'] + 0.5,
        ha='left',
        va='bottom',
    )


def save(fig, stem, formats=('pdf', 'svg', 'png')):
    """Write at the exact figure size (no tight cropping) with stripped metadata."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    meta = {
        'pdf': {'Creator': None, 'Producer': None, 'CreationDate': None},
        'svg': {'Creator': None, 'Date': None},
        'png': {'Software': None},
    }
    out = []
    for fmt in formats:
        p = stem.with_suffix('.' + fmt)
        fig.savefig(p, bbox_inches=None, metadata=meta.get(fmt))
        out.append(p)
    return out


@dataclass
class Finding:
    severity: str
    rule: str
    where: str
    detail: str

    def __str__(self):
        return f'[{self.severity}] {self.rule} @ {self.where}: {self.detail}'


def _rgb(c):
    try:
        return mpl.colors.to_rgb(c)
    except (ValueError, TypeError):
        return None


def _is_grey(rgb, tol=0.03):
    """Neutral colour: tiny channel spread or very low HLS saturation."""
    if rgb is None:
        return False
    return max(rgb) - min(rgb) < tol or colorsys.rgb_to_hls(*rgb)[2] < 0.12


def _muted(rgb):
    """Desaturated mid-tone hue characteristic of infographic designer palettes."""
    if rgb is None or _is_grey(rgb):
        return False
    _, l, s = colorsys.rgb_to_hls(*rgb)
    return s < 0.55 and 0.25 < l < 0.75


def _pastel(rgb):
    if rgb is None or _is_grey(rgb):
        return False
    _, l, _ = colorsys.rgb_to_hls(*rgb)
    return l > 0.78


def lint(fig, target=None, max_hues: int = 3, max_words: int = 4):
    """Inspect a live Matplotlib figure for presentational tells. Returns list[Finding]."""
    out = []
    fig.canvas.draw()
    if target is not None:
        want = width_mm(target)
        have = fig.get_size_inches()[0] / MM
        if abs(have - want) > 0.5:
            out.append(Finding('MAJOR', 'width', 'figure', f'{have:.1f} mm wide, target {want:.1f} mm'))
    hues = set()
    for i, ax in enumerate(fig.axes):
        if not ax.get_visible() or not ax.axison or getattr(ax, '_colorbar', None) is not None:
            continue
        name = f'axes[{i}]'
        pos = ax.get_position()
        if pos.x0 < -1e-3 or pos.y0 < -1e-3 or pos.x1 > 1 + 1e-3 or pos.y1 > 1 + 1e-3:
            out.append(Finding('MAJOR', 'off-canvas', name, 'axes extend beyond the figure edge'))
        is_inset = ax.get_position().width < 0.25 and not ax.get_xticks().size
        sp = ax.spines
        if not is_inset and any(not sp[k].get_visible() for k in ('top', 'bottom', 'left', 'right') if k in sp):
            out.append(Finding('MAJOR', 'open-frame', name, 'spine hidden; close the frame'))
        from matplotlib import lines as mlines
        outward = {'x': mlines.TICKDOWN, 'y': mlines.TICKLEFT}
        for axis, nm in ((ax.xaxis, 'x'), (ax.yaxis, 'y')):
            ticks = axis.get_major_ticks()
            if ticks and ticks[0].tick1line.get_visible() and ticks[0].tick1line.get_marker() == outward[nm]:
                out.append(Finding('MINOR', 'ticks-out', name, f'{nm} ticks point outward'))
        if ax.get_title():
            out.append(Finding(
                'MINOR', 'axes-title', name,
                f'title "{ax.get_title()[:30]}"; use caption or short in-panel tag instead',
            ))
        for t in ax.texts:
            s = t.get_text()
            plain = re.sub(r'\$[^$]*\$', 'X', s).strip()
            if len(plain.split()) > max_words:
                out.append(Finding('MAJOR', 'sentence-in-panel', name, f'"{s[:40]}" -> caption'))
            c = _rgb(t.get_color())
            if c is not None and not _is_grey(c):
                out.append(Finding('MINOR', 'coloured-text', name, f'"{s[:20]}" in colour'))
            if t.get_bbox_patch() is not None:
                out.append(Finding('MINOR', 'text-box', name, f'boxed text "{s[:20]}"'))
        for ln in ax.lines:
            c = _rgb(ln.get_color())
            if c is not None and not _is_grey(c):
                hues.add(tuple(round(v, 2) for v in c))
                if _muted(c):
                    out.append(Finding(
                        'MAJOR', 'muted-palette', name,
                        f'line colour {mpl.colors.to_hex(c)} is desaturated',
                    ))
        for p in ax.patches + [c for c in ax.collections if hasattr(c, 'get_facecolor')]:
            fc = p.get_facecolor()
            fc = fc[0] if getattr(fc, 'ndim', 1) == 2 and len(fc) else fc
            if len(fc) and (len(fc) < 4 or fc[3] > 0):
                c = tuple(fc[:3])
                if _pastel(c):
                    out.append(Finding(
                        'MAJOR', 'pastel-fill', name,
                        f'fill {mpl.colors.to_hex(c)}; use one neutral grey or hatching',
                    ))
        leg = ax.get_legend()
        if leg is not None:
            if leg.get_title().get_text():
                out.append(Finding('MINOR', 'legend-title', name, 'legend has a title'))
            if any(t.get_fontweight() in ('bold', 700) for t in leg.get_texts()):
                out.append(Finding('MAJOR', 'headed-legend', name, 'bold entries in legend'))
    for t in fig.texts:
        if len(re.sub(r'\$[^$]*\$', 'X', t.get_text()).split()) > max_words:
            out.append(Finding('MAJOR', 'sentence-in-figure', 'figure', f'"{t.get_text()[:40]}"'))
        if t.get_fontweight() in ('bold', 700) and len(t.get_text()) > 3:
            out.append(Finding('MAJOR', 'headed-legend', 'figure', f'bold heading "{t.get_text()[:30]}"'))
    if len(hues) > max_hues:
        out.append(Finding(
            'MAJOR', 'too-many-hues', 'figure',
            f'{len(hues)} line hues; use black + red/blue, then line style',
        ))
    seen, uniq = set(), []
    for f in out:
        key = (f.rule, f.where, f.detail)
        if key not in seen:
            seen.add(key)
            uniq.append(f)
    return uniq
