"""Regression tests for distribution checks using isolated temporary fixtures."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('validator', Path(__file__).resolve().parents[1] / 'scripts/validate.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class DistributionChecks(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        for name in ('README.md', 'LICENSE', 'CONTRIBUTING.md', 'VERSION', 'docs/USAGE.md', '.gitattributes'):
            self.write(name, 'Fixture\n')
        self.write('.gitattributes', '* text eol=lf\n')
        for name in validator.SKILLS:
            self.write(f'skills/{name}/LICENSE', 'Fixture\n')
            self.write(f'skills/{name}/SKILL.md', f'---\nname: {name}\ndescription: >\n  A concrete test skill.\n---\n\nFixture\n')
        self.refresh()

    def write(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8', newline='\n')

    def refresh(self):
        self.write(validator.MANIFEST, validator.manifest_text(self.root))

    def run_validator(self, *args):
        return subprocess.run(
            [sys.executable, '-I', '-B', '-S', '-X', 'utf8', validator.__file__, '--root', self.root, *args],
            capture_output=True, encoding='utf-8',
        )

    def test_valid_minimal_project(self):
        self.assertEqual(validator.validate(self.root), [])

    def test_missing_skill_rejected(self):
        self.assertTrue(any('missing skill' in e for e in validator.validate(self.root / 'absent')))

    def test_missing_local_reference_rejected(self):
        self.write('README.md', '[missing](docs/missing.md)\n')
        self.assertTrue(any('broken local link' in e for e in validator.validate(self.root)))

    def test_reference_cannot_escape_project(self):
        self.write('README.md', '[outside](../outside.md)\n')
        self.assertTrue(any('escapes project' in e for e in validator.validate(self.root)))

    def test_normal_external_url_allowed(self):
        self.write('README.md', '[docs](https://example.org/docs)\n')
        self.refresh()
        self.assertEqual(validator.validate(self.root), [])

    def test_content_change_detected(self):
        self.write('docs/USAGE.md', 'Changed after packaging\n')
        self.assertTrue(any('manifest mismatch' in e for e in validator.validate(self.root)))

    def test_mismatched_skill_name_rejected(self):
        self.write('skills/science-ledger/SKILL.md', '---\nname: another-skill\ndescription: A test\n---\n')
        self.assertTrue(any('name does not match' in e for e in validator.validate(self.root)))

    def test_third_party_pdf_rejected(self):
        self.write('paper.pdf', 'a document should not be bundled\n')
        self.assertTrue(any('unexpected bundled document' in e for e in validator.validate(self.root)))

    def test_copied_personal_path_rejected(self):
        self.write('README.md', 'Local source: ' + 'Z:' + '/private/project\n')
        self.assertTrue(any('personal absolute path' in e for e in validator.validate(self.root)))

    def test_unfinished_description_rejected(self):
        text = '---\nname: science-ledger\ndescription: >\n---\n'
        self.assertTrue(validator.metadata_errors(text, 'science-ledger'))

    def test_internal_measurement_table_rejected(self):
        self.write('docs/USAGE.md', '| Our drafts (range) | Human references |\n')
        self.assertTrue(any('internal coordination marker' in e for e in validator.validate(self.root)))

    def test_lf_checkout_rule_required(self):
        self.write('.gitattributes', '* text=auto\n')
        self.assertTrue(any('LF checkout rule' in e for e in validator.validate(self.root)))

    def test_shared_prose_diag_drift_rejected(self):
        self.write('skills/paper-author/scripts/prose_diag.py', 'x = 1\n')
        self.write('skills/paper-editor/scripts/prose_diag.py', 'x = 2\n')
        self.assertTrue(any('shared script differs: prose_diag.py' in e for e in validator.validate(self.root)))

    def test_private_exemplars_ignored_by_validator_and_manifest(self):
        self.write('skills/paper-author/exemplars/local/private_paper.pdf', 'private pdf content\n')
        self.write('skills/paper-author/exemplars/EXEMPLARS.local.md', '# Private register card\n')
        self.assertEqual(validator.validate(self.root), [])
        m = validator.manifest_text(self.root)
        self.assertNotIn('private_paper.pdf', m)
        self.assertNotIn('EXEMPLARS.local.md', m)

    def test_extra_deny_patterns_catch_custom_terms(self):
        self.write('README.md', 'Contains secret_codename_42 inside prose.\n')
        self.refresh()
        self.assertTrue(any('local deny pattern' in e for e in validator.validate(
            self.root, extra_deny_patterns=('secret_codename_42',)
        )))

    def test_local_deny_file_stays_out_of_manifest_with_or_without_flag(self):
        before = (self.root / validator.MANIFEST).read_bytes()
        rules = self.root / '.deny-patterns.local'
        self.write(rules.name, 'fixture_tag_42\n')
        self.write('docs/.deny-patterns.local', 'fixture_tag_42\n')
        self.write('skills/.deny-patterns.local', 'fixture_tag_42\n')
        self.assertEqual(validator.validate(self.root), [])
        proc = self.run_validator('--deny-patterns', rules, '--write-manifest')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual((self.root / validator.MANIFEST).read_bytes(), before)
        self.assertEqual(validator.validate(self.root), [])

    def test_unprotected_rules_inside_project_cannot_refresh_manifest(self):
        before = (self.root / validator.MANIFEST).read_bytes()
        self.write('docs/custom.rules', 'fixture_tag_42\n')
        proc = self.run_validator('--deny-patterns', self.root / 'docs/custom.rules', '--write-manifest')
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('.deny-patterns.local', proc.stderr)
        self.assertEqual((self.root / validator.MANIFEST).read_bytes(), before)

    def test_local_rules_cover_packaged_text_and_redact_matches(self):
        files = ['data.MD', 'code.py', 'table.csv', 'data.json', 'draft.tex', 'plot.svg', 'NOTES']
        for name in files:
            self.write(name, '# fixture_tag_42\n')
        self.refresh()
        errors = validator.validate(self.root, extra_deny_patterns=(r'fixture_tag_\d+',))
        self.assertEqual(len(errors), len(files))
        for name in files:
            self.assertTrue(any(name in error for error in errors), name)
        self.assertNotIn('fixture_tag', '\n'.join(errors))

    def test_broken_link_does_not_echo_a_denied_term(self):
        self.write('README.md', '[internal](docs/fixture_tag_42.md)\n')
        self.refresh()
        errors = validator.validate(self.root, extra_deny_patterns=('fixture_tag_42',))
        self.assertTrue(any('broken local link' in e for e in errors))
        self.assertTrue(any('local deny pattern' in e for e in errors))
        self.assertNotIn('fixture_tag_42', '\n'.join(errors))

    def test_external_bom_rules_preserve_first_match_and_line_numbers(self):
        before = (self.root / validator.MANIFEST).read_bytes()
        self.write('README.md', 'fixture_one and fixture_two\n')
        with tempfile.TemporaryDirectory() as folder:
            rules = Path(folder) / 'custom rules'
            rules.write_text('fixture_one\n  # ignored\n\nfixture_two\n', encoding='utf-8-sig')
            proc = self.run_validator('--deny-patterns', rules, '--write-manifest')
        self.assertEqual(proc.returncode, 1)
        self.assertIn('line 1', proc.stdout)
        self.assertIn('line 4', proc.stdout)
        self.assertIn('README.md', proc.stdout)
        self.assertNotIn('fixture_', proc.stdout + proc.stderr)
        self.assertEqual((self.root / validator.MANIFEST).read_bytes(), before)

    def test_invalid_regex_is_reported_by_line_without_disclosure(self):
        rules = self.root / '.deny-patterns.local'
        self.write(rules.name, '# comment\n\n(?P<fixture_secret>broken\n')
        proc = self.run_validator('--deny-patterns', rules, '--write-manifest')
        self.assertNotEqual(proc.returncode, 0)
        message = proc.stdout + proc.stderr
        self.assertIn('line 3', message)
        self.assertNotIn('fixture_secret', message)
        self.assertNotIn('Traceback', message)

    def test_unreadable_rules_stop_validation_cleanly(self):
        rules = self.root / '.deny-patterns.local'
        for data in (None, b'\xff'):
            with self.subTest(data=data):
                if data is not None:
                    rules.write_bytes(data)
                proc = self.run_validator('--deny-patterns', rules)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn('--deny-patterns', proc.stderr)
                self.assertNotIn('Traceback', proc.stderr)


if __name__ == '__main__':
    unittest.main()
