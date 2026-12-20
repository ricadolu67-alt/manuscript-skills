"""Reproducible teaching figure for examples/heat_demo using paper-figure's physstyle."""
from pathlib import Path
import sys

import matplotlib as mpl
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / 'skills/paper-figure/scripts'))
import physstyle as ps  # noqa: E402


def build_figure():
    theta = np.linspace(0.0, np.pi, 400)
    g_stable = 1.0 - 4.0 * 0.49 * np.sin(theta / 2.0) ** 2
    g_unstable = 1.0 - 4.0 * 0.52 * np.sin(theta / 2.0) ** 2

    ps.apply('JFM')
    mpl.rcParams['svg.hashsalt'] = 'manuscript-skills-heat-demo'
    fig = ps.figure('jfm.text', height_mm=56.0)
    ax = ps.axes_mm(fig, 15.0, 12.0, 114.0, 38.0)

    ax.axhline(-1.0, color=ps.GREY, linestyle=':', linewidth=0.7)
    ax.axhline(1.0, color=ps.GREY_LIGHT, linestyle=':', linewidth=0.6)
    ax.plot(theta / np.pi, g_stable, color=ps.K, linestyle='-', label=r'$r = 0.49$ (stable)')
    ax.plot(theta / np.pi, g_unstable, color=ps.RED, linestyle='--', label=r'$r = 0.52$ (unstable)')
    ax.plot([1.0], [g_unstable[-1]], marker='o', color=ps.RED, mfc='white', markersize=4.0,
            clip_on=False, zorder=5)

    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-1.25, 1.15)
    ax.set_xlabel(r'Normalized wavenumber $k\Delta x / \pi$')
    ax.set_ylabel(r'Amplification factor $G(k)$')
    ax.legend(loc='lower left', bbox_to_anchor=(0.02, 0.14))
    ps.panel_label(ax, 'a')
    return fig


def main():
    out_dir = Path(__file__).resolve().parent
    with mpl.rc_context():
        fig = build_figure()
        findings = ps.lint(fig, target='jfm.text')
        if findings:
            for item in findings:
                print(item)
            raise SystemExit(1)

        saved = ps.save(fig, out_dir / 'fig_amplification', formats=('svg',))
        svg_path = saved[0]
        svg_path.write_text(svg_path.read_text(encoding='utf-8').replace('\r\n', '\n'), encoding='utf-8', newline='\n')
        print(f'Wrote clean JFM teaching SVG: {svg_path}')


if __name__ == '__main__':
    main()
