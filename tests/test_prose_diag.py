"""Unit tests for skills/paper-editor/scripts/prose_diag.py."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'prose_diag',
    REPO_ROOT / 'skills/paper-editor/scripts/prose_diag.py',
)
prose_diag = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prose_diag)


class ProseDiagTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, content):
        p = self.dir / name
        p.write_text(content, encoding='utf-8', newline='\n')
        return p

    def test_short_title_caption_parsed(self):
        tex = self.write('main.tex', r'''
\documentclass{article}
\begin{document}
\section{Intro}
See Figure~\ref{fig:one}.
\begin{figure}
\caption[Short title]{A full caption describing the plotted curve across three grid sizes.}
\label{fig:one}
\end{figure}
\end{document}
''')
        rep = prose_diag.analyze(tex)
        self.assertEqual(len(rep['captions']), 1)
        self.assertEqual(rep['captions'][0]['label'], 'fig:one')
        self.assertGreaterEqual(rep['captions'][0]['words'], 10)

    def test_missing_input_reported_explicitly(self):
        tex = self.write('main.tex', r'''
\documentclass{article}
\begin{document}
\section{Intro}
We begin here.
\input{nonexistent_section}
\end{document}
''')
        rep = prose_diag.analyze(tex)
        self.assertEqual(len(rep['missing_inputs']), 1)
        self.assertIn('nonexistent_section', rep['missing_inputs'][0])

    def test_mixed_voice_and_dangling_participle_detected(self):
        tex = self.write('main.tex', r'''
\documentclass{article}
\begin{document}
\section{Introduction}
We analyze the linear system.
It is shown that the energy decays monotonically.
Integrating the equation, the bound follows immediately.
\end{document}
''')
        rep = prose_diag.analyze(tex)
        self.assertEqual(len(rep['voice_by_section']), 1)
        self.assertTrue(rep['voice_by_section'][0]['mixed'])
        self.assertEqual(len(rep['dangling_participles']), 1)

    def test_redefined_symbol_across_sections_detected(self):
        tex = self.write('main.tex', r'''
\documentclass{article}
\begin{document}
\section{Model}
Let $H$ be the Hamiltonian operator on the domain.
\appendix
\section{Discretization}
Define $H$ as the half-period advance matrix.
\end{document}
''')
        rep = prose_diag.analyze(tex)
        self.assertIn('H', rep['redefined_symbols'])

    def test_supplement_out_of_range_figure_detected(self):
        main = self.write('main.tex', r'''
\documentclass{article}
\begin{document}
\section{Results}
See Figure~\ref{fig:a}.
\begin{figure}
\caption{First figure.}
\label{fig:a}
\end{figure}
\end{document}
''')
        supp = self.write('supp.tex', r'''
\documentclass{article}
\begin{document}
This extends figure 2 of the main paper.
\end{document}
''')
        rep = prose_diag.analyze(main, supp_path=supp)
        self.assertEqual(len(rep['supplement_refs']), 1)
        self.assertTrue(rep['supplement_refs'][0]['out_of_range'])

    def test_heat_demo_fixture_runs_and_flags_planted_issues(self):
        demo = REPO_ROOT / 'examples/heat_demo'
        rep = prose_diag.analyze(demo / 'main_before.tex', supp_path=demo / 'supp.tex')
        self.assertEqual(rep['missing_inputs'], [])
        self.assertIn('r', rep['redefined_symbols'])
        self.assertTrue(any(v['mixed'] for v in rep['voice_by_section']))
        self.assertTrue(rep['dangling_participles'])
        self.assertTrue(rep['hardcoded_refs'])
        self.assertTrue(any(sr['out_of_range'] for sr in rep['supplement_refs']))


if __name__ == '__main__':
    unittest.main()
