"""Unit tests for skills/paper-verifier/scripts/compare_values.py."""

from decimal import Decimal
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'compare_values',
    REPO_ROOT / 'skills/paper-verifier/scripts/compare_values.py',
)
compare_values = importlib.util.module_from_spec(SPEC)
sys.modules['compare_values'] = compare_values
SPEC.loader.exec_module(compare_values)

BOUNDS_SPEC = importlib.util.spec_from_file_location(
    'check_bounds',
    REPO_ROOT / 'skills/paper-verifier/scripts/check_bounds.py',
)
check_bounds = importlib.util.module_from_spec(BOUNDS_SPEC)
sys.modules['check_bounds'] = check_bounds
BOUNDS_SPEC.loader.exec_module(check_bounds)


class CompareValuesTests(unittest.TestCase):
    def test_bundled_heat_demo_checks_pass(self):
        p = REPO_ROOT / 'examples/heat_demo/numeric_checks.json'
        payload = json.loads(
            p.read_text(encoding='utf-8-sig'),
            object_pairs_hook=compare_values.unique,
            parse_float=Decimal,
            parse_int=Decimal,
        )
        out = compare_values.compare(payload)
        self.assertEqual(len(out), 2)
        self.assertTrue(all(row['status'] == 'PASS' for row in out))
        self.assertIn('absolute_error_approx', out[0])

    def test_large_error_at_inclusive_limit(self):
        row = {'id': 'big', 'reference': '0', 'actual': '1e400', 'atol': '1e400', 'op': '<='}
        result = compare_values.compare({'checks': [row]})[0]
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['absolute_error'], str(10**400))
        self.assertEqual(Decimal(result['absolute_error_approx']), Decimal('1e400'))

    def test_tiny_error_stays_nonzero(self):
        row = {'id': 'tiny', 'reference': '0', 'actual': '1e-400', 'atol': '0', 'op': '<='}
        result = compare_values.compare({'checks': [row]})[0]
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['absolute_error'], f'1/{10**400}')
        self.assertEqual(Decimal(result['absolute_error_approx']), Decimal('1e-400'))

    def test_digit_separators_must_be_between_digits(self):
        row = {'id': 'sep', 'reference': '1', 'actual': '1_000e-3', 'atol': '0', 'op': '<='}
        self.assertEqual(compare_values.compare({'checks': [row]})[0]['status'], 'PASS')
        for value in ('1_.0', '1__0', '_1', '1_', '1e_0'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                compare_values.compare({'checks': [dict(row, actual=value)]})

    def test_large_relative_error_does_not_change_strict_comparison(self):
        row = {'id': 'ratio', 'reference': '1e-200', 'actual': '1e200', 'atol': '1e200', 'op': '<'}
        result = compare_values.compare({'checks': [row]})[0]
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['relative_error'], str(10**400 - 1))
        self.assertEqual(Decimal(result['relative_error_approx']), Decimal('1e400'))

    def test_exact_boundary_strict_vs_inclusive(self):
        data_lt = {
            'checks': [
                {'id': 'b1', 'reference': '1.0', 'actual': '1.1', 'atol': '0.1', 'op': '<'},
            ]
        }
        self.assertEqual(compare_values.compare(data_lt)[0]['status'], 'FAIL')

        data_le = {
            'checks': [
                {'id': 'b1', 'reference': '1.0', 'actual': '1.1', 'atol': '0.1', 'op': '<='},
            ]
        }
        self.assertEqual(compare_values.compare(data_le)[0]['status'], 'PASS')

    def test_duplicate_json_key_rejected(self):
        raw = '{"checks": [{"id": "a", "id": "b", "reference": "1", "actual": "1", "atol": "1", "op": "<="}]}'
        with self.assertRaises(ValueError):
            json.loads(raw, object_pairs_hook=compare_values.unique, parse_float=Decimal, parse_int=Decimal)

    def test_zero_reference_requires_explicit_atol(self):
        data = {
            'checks': [
                {'id': 'z', 'reference': '0', 'actual': '0.001', 'rtol': '1e-2', 'op': '<='},
            ]
        }
        with self.assertRaises(ValueError):
            compare_values.compare(data)

    def test_expected_ids_mismatch_and_oversized_exponent_rejected(self):
        mismatch = {
            'expected_ids': ['a', 'b'],
            'checks': [{'id': 'a', 'reference': '1', 'actual': '1', 'atol': '1e-3', 'op': '<='}],
        }
        with self.assertRaises(ValueError):
            compare_values.compare(mismatch)

        huge = {
            'checks': [{'id': 'h', 'reference': '1e2000', 'actual': '1', 'atol': '1', 'op': '<='}],
        }
        with self.assertRaises(ValueError):
            compare_values.compare(huge)

    def test_missing_required_field_rejected_cleanly(self):
        missing = {'checks': [{'id': 'm', 'reference': '1', 'actual': '1', 'atol': '0.1'}]}
        with self.assertRaises(ValueError) as ctx:
            compare_values.compare(missing)
        self.assertIn('missing required fields', str(ctx.exception))

    def test_summary_and_require_complete_cli(self):
        demo = REPO_ROOT / 'examples/heat_demo/numeric_checks.json'
        proc = subprocess.run(
            [sys.executable, '-I', '-S', compare_values.__file__, '--summary', '--require-complete', str(demo)],
            capture_output=True, encoding='utf-8',
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report['coverage'], 'COMPLETE')
        self.assertEqual(report['checked'], 2)
        self.assertEqual(report['failed'], 0)

        with tempfile.TemporaryDirectory() as td:
            no_ids = Path(td) / 'no_ids.json'
            no_ids.write_text(
                json.dumps({'checks': [{'id': 'x', 'reference': '1', 'actual': '1', 'atol': '0.1', 'op': '<='}]}),
                encoding='utf-8',
            )
            proc2 = subprocess.run(
                [sys.executable, '-I', '-S', compare_values.__file__, '--summary', '--require-complete', str(no_ids)],
                capture_output=True, encoding='utf-8',
            )
            self.assertEqual(proc2.returncode, 2)
            self.assertEqual(json.loads(proc2.stdout)['coverage'], 'UNKNOWN')


class CheckBoundsTests(unittest.TestCase):
    def test_bundled_heat_demo_bounds_pass(self):
        p = REPO_ROOT / 'examples/heat_demo/bounds_checks.json'
        proc = subprocess.run(
            [sys.executable, '-I', '-S', check_bounds.__file__, str(p)],
            capture_output=True, encoding='utf-8',
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report['coverage'], 'COMPLETE')
        self.assertTrue(all(r['status'] == 'PASS' for r in report['results']))

    def test_rounding_interval_inconclusive_and_fail_exit_codes(self):
        inconclusive_doc = {
            'expected_ids': ['edge'],
            'checks': [{
                'id': 'edge',
                'left': {'at': 'table 1', 'value': '2.5', 'nearest_step': '0.1'},
                'op': '<',
                'right': {'at': 'threshold', 'value': '2.55'},
            }],
        }
        out, code = check_bounds.evaluate(inconclusive_doc)
        self.assertEqual(code, 3)
        self.assertEqual(out['results'][0]['status'], 'INCONCLUSIVE')

        fail_doc = {
            'expected_ids': ['bad'],
            'checks': [{
                'id': 'bad',
                'left': {'at': 'interval A', 'lo': '1.2', 'hi': '1.4'},
                'op': '<',
                'right': {'at': 'bound B', 'value': '1.1'},
            }],
        }
        out2, code2 = check_bounds.evaluate(fail_doc)
        self.assertEqual(code2, 1)
        self.assertEqual(out2['results'][0]['status'], 'FAIL')

    def test_off_grid_rounding_and_reversed_interval_rejected(self):
        off_grid = {
            'checks': [{
                'id': 'g',
                'left': {'at': 't', 'value': '2.53', 'nearest_step': '0.1'},
                'op': '<',
                'right': {'at': 'b', 'value': '3'},
            }],
        }
        with self.assertRaises(ValueError):
            check_bounds.evaluate(off_grid)

        reversed_iv = {
            'checks': [{
                'id': 'r',
                'left': {'at': 't', 'lo': '2', 'hi': '1'},
                'op': '<=',
                'right': {'at': 'b', 'value': '3'},
            }],
        }
        with self.assertRaises(ValueError):
            check_bounds.evaluate(reversed_iv)


if __name__ == '__main__':
    unittest.main()
