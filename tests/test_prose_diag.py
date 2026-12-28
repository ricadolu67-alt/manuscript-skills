"""Unit tests for skills/paper-editor/scripts/prose_diag.py."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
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

    def test_percent_after_backslash_runs(self):
        for n in range(7):
            with self.subTest(backslashes=n):
                prefix = 'rate' + '\\' * n
                source = prefix + '% retained % hidden\nNext line.\n'
                expected = prefix + ('% retained ' if n % 2 else '') + '\nNext line.\n'
                main = self.write('main.tex', source)
                self.assertEqual(prose_diag.read_tree(main), expected)
                report = prose_diag.trace_source(main, expected=['retained', 'hidden', 'Next line.'])
                self.assertEqual([m['count'] for m in report['matches']], [n % 2, 0, 1])

    def test_comment_after_line_break_cannot_load_a_file(self):
        self.write('hidden.tex', 'Only in a commented input.')
        self.write('section.tex', r'Row\\% \input{hidden} \include{missing}' + '\n' + r'Gain: 5\%.')
        main = self.write('main.tex', r'\input{section}')
        missing = []
        self.assertEqual(prose_diag.read_tree(main, missing=missing), 'Row\\\\\nGain: 5\\%.')
        self.assertEqual(missing, [])
        report = prose_diag.trace_source(main, expected=[r'Gain: 5\%.'])
        self.assertFalse(report['needs_review'])
        self.assertEqual([Path(f).name for f in report['files']], ['main.tex', 'section.tex'])

    def test_cli_ignores_commented_claims_in_both_documents(self):
        main = self.write('main.tex', r'First row\\% removed condition')
        supp = self.write('supp.tex', r'50\% observed\\% removed estimate')
        for skill in ('paper-author', 'paper-editor'):
            with self.subTest(skill=skill):
                script = REPO_ROOT / 'skills' / skill / 'scripts/prose_diag.py'
                result = subprocess.run(
                    [sys.executable, '-I', '-S', str(script), str(main), '--check-sources',
                     '--supp', str(supp), '--require-main', 'removed condition',
                     '--require-supp', 'removed estimate', '--require-supp', r'50\% observed'],
                    capture_output=True, encoding='utf-8',
                )
                self.assertEqual(result.returncode, 1, msg=result.stderr)
                report = json.loads(result.stdout)
                for part, counts in [('main', [0]), ('supplement', [0, 1])]:
                    self.assertTrue(report[part]['needs_review'])
                    self.assertEqual([m['count'] for m in report[part]['matches']], counts)

    def test_check_sources_and_require_literal_flags(self):
        self.write('sec.tex', 'This section establishes exact decay for $r \\le 1/2$.\n')
        main = self.write('main.tex', '\\documentclass{article}\n\\begin{document}\n\\input{sec}\n\\end{document}\n')
        supp = self.write('supp.tex', 'Supplementary verification table.\n')

        proc = subprocess.run(
            [
                sys.executable, '-I', '-S', prose_diag.__file__, str(main),
                '--check-sources', '--supp', str(supp),
                '--require-main', 'exact decay for $r \\le 1/2$',
                '--require-supp', 'Supplementary verification',
            ],
            capture_output=True, encoding='utf-8',
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertFalse(data['main']['needs_review'])
        self.assertEqual(len(data['main']['files']), 2)
        self.assertEqual(data['main']['matches'][0]['count'], 1)
        self.assertFalse(data['supplement']['needs_review'])

        proc_miss = subprocess.run(
            [
                sys.executable, '-I', '-S', prose_diag.__file__, str(main),
                '--require-main', 'nonexistent phrase',
            ],
            capture_output=True, encoding='utf-8',
        )
        self.assertEqual(proc_miss.returncode, 1)
        self.assertTrue(json.loads(proc_miss.stdout)['main']['needs_review'])


if __name__ == '__main__':
    unittest.main()
