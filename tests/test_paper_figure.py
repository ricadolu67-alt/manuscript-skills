"""Unit tests for skills/paper-figure scripts (journal_style, check_delivery, physstyle)."""

import importlib.util
from pathlib import Path
import sys
import tempfile
import types
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
PF_SCRIPTS = REPO_ROOT / 'skills/paper-figure/scripts'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


journal_style = _load('journal_style', PF_SCRIPTS / 'journal_style.py')
check_delivery = _load('check_delivery', PF_SCRIPTS / 'check_delivery.py')

try:
    import matplotlib
    matplotlib.use('Agg')
    physstyle = _load('physstyle', PF_SCRIPTS / 'physstyle.py')
    HAS_MPL = True
except ModuleNotFoundError:
    physstyle = None
    HAS_MPL = False

HAS_FITZ = importlib.util.find_spec('fitz') is not None
HAS_PIL = importlib.util.find_spec('PIL') is not None


def _delivery_args(**overrides):
    defaults = dict(width_mm=None, height_mm=None, dpi=None, min_pt=None, tol_mm=0.1, font_pattern=None, strict=False)
    defaults.update(overrides)
    return types.SimpleNamespace(**defaults)


class JournalStyleTests(unittest.TestCase):
    def test_journal_routing(self):
        jfm = journal_style.resolve('Journal of Fluid Mechanics')
        self.assertEqual(jfm['style'], 'physstyle')
        self.assertEqual(jfm['preset'], 'jfm')
        self.assertEqual(jfm['font'], 'serif')
        self.assertEqual(jfm['widths_mm'], [134.96])

        prl = journal_style.resolve('Physical Review Letters')
        self.assertEqual(prl['preset'], 'prl')
        self.assertEqual(prl['widths_mm'], [86.0, 178.0])

        spe = journal_style.resolve('SPE Journal')
        self.assertEqual(spe['preset'], 'engineering')
        self.assertEqual(spe['font'], 'sans')

        eng = journal_style.resolve('engineering')
        self.assertEqual(eng['preset'], 'engineering')
        self.assertEqual(eng['font'], 'sans')

        arma = journal_style.resolve('ARMA')
        self.assertEqual(arma['preset'], 'math')
        self.assertEqual(arma['font'], 'serif')

        nat = journal_style.resolve('Nature')
        self.assertEqual(nat['style'], 'nature')
        self.assertEqual(nat['widths_mm'], [89.0, 183.0])

        default = journal_style.resolve('')
        self.assertEqual(default['style'], 'physstyle')
        self.assertEqual(default['preset'], 'physics')

    def test_unknown_style_rejected(self):
        with self.assertRaises(ValueError):
            journal_style.resolve('JFM', style='nonexistent')


class CheckDeliverySvgTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, content):
        p = self.dir / name
        p.write_text(content, encoding='utf-8', newline='\n')
        return p

    def test_valid_svg_passes(self):
        svg = self.write(
            'ok.svg',
            '<svg xmlns="http://www.w3.org/2000/svg" width="134.96mm" height="60mm">'
            '<text x="10" y="20">r = 0.5</text></svg>\n',
        )
        rep = check_delivery.inspect(svg, _delivery_args(width_mm=134.96, height_mm=60.0))
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['review'], [])
        self.assertEqual(rep['text_nodes'], 1)
        self.assertEqual(len(rep['sha256']), 64)

    def test_outlined_svg_and_external_image_flagged_for_review(self):
        svg = self.write(
            'outlined.svg',
            '<svg xmlns="http://www.w3.org/2000/svg" width="86mm" height="50mm">'
            '<path d="M0 0 L10 10"/><image href="external.png"/></svg>\n',
        )
        rep = check_delivery.inspect(svg, _delivery_args(width_mm=86.0))
        self.assertEqual(rep['errors'], [])
        self.assertTrue(any('no SVG text nodes' in r for r in rep['review']))
        self.assertTrue(any('external SVG image' in r for r in rep['review']))

    def test_wrong_svg_width_is_error(self):
        svg = self.write(
            'bad_width.svg',
            '<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="50mm">'
            '<text x="5" y="10">x</text></svg>\n',
        )
        rep = check_delivery.inspect(svg, _delivery_args(width_mm=134.96))
        self.assertTrue(any('unexpected width' in e for e in rep['errors']))


@unittest.skipUnless(HAS_MPL, 'matplotlib not installed in this environment')
class PhysStyleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_clean_jfm_figure_lints_clean_and_exports_exact_svg(self):
        import matplotlib as mpl
        import matplotlib.pyplot as plt

        with mpl.rc_context():
            physstyle.apply('JFM')
            fig = physstyle.figure('jfm.text', height_mm=60.0)
            ax = physstyle.axes_mm(fig, 14, 11, 114, 42)
            ax.plot([0, 1, 2], [0, 1, 0.5], color=physstyle.K, label='$r = 0.49$')
            ax.plot([0, 1, 2], [0, 1.2, 1.8], color=physstyle.RED, linestyle='--', label='$r = 0.52$')
            ax.set_xlabel('$n$')
            ax.set_ylabel('$\\|u^n\\|_2$')
            ax.legend()
            physstyle.panel_label(ax, 'a')
            findings = physstyle.lint(fig, target='jfm.text')
            self.assertEqual(findings, [])
            saved = physstyle.save(fig, self.dir / 'fig_jfm', formats=('svg',))
            plt.close(fig)

        rep = check_delivery.inspect(saved[0], _delivery_args(width_mm=134.96, height_mm=60.0))
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['review'], [])

    def test_lint_catches_open_frame_muted_palette_sentence_and_width(self):
        import matplotlib as mpl
        import matplotlib.pyplot as plt

        with mpl.rc_context():
            physstyle.apply('JFM')
            fig = physstyle.figure(100.0, height_mm=55.0)
            ax = physstyle.axes_mm(fig, 12, 10, 80, 38)
            ax.spines['top'].set_visible(False)
            ax.plot([0, 1], [0, 1], color='#7a91a8')
            ax.text(0.2, 0.5, 'This is a long sentence inside the panel')
            findings = physstyle.lint(fig, target='jfm.text')
            plt.close(fig)

        rules = {f.rule for f in findings}
        self.assertIn('width', rules)
        self.assertIn('open-frame', rules)
        self.assertIn('muted-palette', rules)
        self.assertIn('sentence-in-panel', rules)

    def test_font_routing_consistency(self):
        import matplotlib as mpl

        for venue, expected in (
            ('SPE Journal', ['sans-serif']),
            ('WRR', ['sans-serif']),
            ('engineering', ['sans-serif']),
            ('Nature', ['sans-serif']),
            ('JFM', ['serif']),
            ('ARMA', ['serif']),
        ):
            with mpl.rc_context():
                physstyle.apply(venue)
                self.assertEqual(mpl.rcParams['font.family'], expected, msg=f'venue={venue}')

    @unittest.skipUnless(HAS_FITZ and HAS_PIL, 'PyMuPDF and Pillow required for PDF/PNG delivery roundtrip')
    def test_jfm_pdf_svg_png_strict_delivery_roundtrip(self):
        import matplotlib as mpl
        import matplotlib.pyplot as plt

        with mpl.rc_context():
            physstyle.apply('JFM')
            fig = physstyle.figure('jfm.text', height_mm=60.0)
            ax = physstyle.axes_mm(fig, 14, 11, 114, 42)
            ax.plot([0, 1, 2], [0, 1, 0.5], color=physstyle.K, label='$r = 0.49$')
            ax.set_xlabel('$n$')
            ax.set_ylabel('$E$')
            ax.legend()
            physstyle.panel_label(ax, 'a')
            self.assertEqual(physstyle.lint(fig, target='jfm.text'), [])
            saved = physstyle.save(fig, self.dir / 'fig_full', formats=('pdf', 'svg', 'png'))
            plt.close(fig)

        for artifact in saved:
            rep = check_delivery.inspect(
                artifact,
                _delivery_args(width_mm=134.96, height_mm=60.0, dpi=600.0, min_pt=7.5, strict=True),
            )
            self.assertEqual(rep['errors'], [], msg=f'artifact={artifact.name}: {rep}')
            self.assertEqual(rep['review'], [], msg=f'artifact={artifact.name}: {rep}')
            if artifact.suffix == '.pdf':
                fe = rep['font_embedding']
                self.assertEqual(fe['status'], 'all_embedded', msg=f'pdf font_embedding: {fe}')
                self.assertGreater(fe['total'], 0)
                self.assertEqual(fe['embedded'], fe['total'])


if __name__ == '__main__':
    unittest.main()
