"""Unit tests for skills/science-ledger/scripts/ledger_check.py."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'ledger_check',
    REPO_ROOT / 'skills/science-ledger/scripts/ledger_check.py',
)
ledger_check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ledger_check)


VALID_LEDGER = '''# LEDGER_PUBLIC — Sample

- ledger_version: 1.0
- source_versions: v1
- date: 2026-12-20

## P1 Core contribution

- core_contribution: Exact bound holds on domain D.
- reader_change: Replaces asymptotic bound with finite-sample threshold.

## P2 Shared setting

- S1: Real domain D = [0, 1].

## P3 Claims

### C1 Main bound

- role: DECISIVE
- statement: For x in D, f(x) <= 1.
- basis: THEOREM
- assertion: ESTABLISHED
- truth_conditions: S1; x in D.
- reader_condition: on the unit interval
- evidence: Theorem 1.
- prior_work: Classical bound on [0, 1/2].
- do_not_say: Holds on all of R.
- plain_reading: The function never exceeds 1 on [0, 1].
- mechanism: Convexity forces the maximum onto the endpoints.
- surprise: none
- story_role: payoff

## P4 Implications and comparisons

### I1 Tight endpoint value

- statement: Equality holds at x = 1.
- from: C1
- regime: S1
- why_it_matters: Proves the constant 1 cannot be improved.

## P5 Relations that fix the order of presentation

- Present S1 before C1.
'''


class LedgerCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, content):
        p = self.dir / name
        p.write_text(content, encoding='utf-8', newline='\n')
        return p

    def test_valid_ledger_passes(self):
        p = self.write('LEDGER_PUBLIC.md', VALID_LEDGER)
        rep = ledger_check.check_public_ledger(p)
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['decisive_claims'], ['C1'])

    def test_internal_leak_rejected(self):
        leaked = VALID_LEDGER + '\n- note: still NOT_CHECKED in checks.csv\n'
        p = self.write('LEDGER_PUBLIC.md', leaked)
        rep = ledger_check.check_public_ledger(p)
        self.assertTrue(any('internal leak' in e for e in rep['errors']))

    def test_check_status_and_unix_home_path_leaks_rejected(self):
        leaked = VALID_LEDGER + '\n- check_status: FAIL\n- path: /home/example/output/run.log\n'
        p = self.write('LEDGER_PUBLIC.md', leaked)
        rep = ledger_check.check_public_ledger(p)
        self.assertTrue(any('internal status field' in e for e in rep['errors']))
        self.assertTrue(any('local absolute path' in e for e in rep['errors']))

    def test_unknown_claim_and_blank_ids_rejected_and_hold(self):
        unknown_csv = self.write(
            'unknown.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            'C999,MAJOR,TRUE,CHK1,Nonexistent claim,PASS\n',
        )
        rep1 = ledger_check.check_checks_csv(unknown_csv, known_claims={'C1'}, decisive_claims=['C1'])
        self.assertTrue(rep1['errors'])
        self.assertEqual(rep1['gate_status'], 'HOLD')

        blank_csv = self.write(
            'blank.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            ',MAJOR,TRUE,,Empty ids,PASS\n',
        )
        rep2 = ledger_check.check_checks_csv(blank_csv, known_claims={'C1'}, decisive_claims=['C1'])
        self.assertTrue(any('missing claim_id' in e for e in rep2['errors']))
        self.assertTrue(any('missing check_id' in e for e in rep2['errors']))
        self.assertEqual(rep2['gate_status'], 'HOLD')

    def test_critical_nonrequired_and_missing_decisive_coverage_hold(self):
        crit_csv = self.write(
            'crit_false.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            'C1,CRITICAL,FALSE,CHK1,Misclassified critical,FAIL\n',
        )
        rep1 = ledger_check.check_checks_csv(crit_csv, known_claims={'C1'}, decisive_claims=['C1'])
        self.assertTrue(any('CRITICAL check cannot be marked' in e for e in rep1['errors']))
        self.assertEqual(rep1['gate_status'], 'HOLD')

        partial_csv = self.write(
            'partial.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            'C1,MAJOR,TRUE,CHK1,C1 ok,PASS\n',
        )
        rep2 = ledger_check.check_checks_csv(partial_csv, known_claims={'C1', 'C2'}, decisive_claims=['C1', 'C2'])
        self.assertEqual(rep2['gate_status'], 'HOLD')
        self.assertTrue(any('C2: DECISIVE claim has no required_for_main_claim=TRUE' in b for b in rep2['blocking_items']))

    def test_duplicate_csv_headers_rejected_and_hold(self):
        dup_csv = self.write(
            'dup.csv',
            'claim_id,criticality,required_for_main_claim,check_id,check_status,check_status\n'
            'C1,CRITICAL,TRUE,CHK1,FAIL,PASS\n',
        )
        rep = ledger_check.check_checks_csv(dup_csv, known_claims={'C1'}, decisive_claims=['C1'])
        self.assertTrue(any('duplicate column header: check_status' in e for e in rep['errors']))
        self.assertEqual(rep['gate_status'], 'HOLD')

    def test_decisive_covered_only_by_nonrequired_checks_holds(self):
        minor_only_csv = self.write(
            'minor_only.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            'C1,MINOR,FALSE,CAPTION,Caption only,PASS\n',
        )
        rep = ledger_check.check_checks_csv(minor_only_csv, known_claims={'C1'}, decisive_claims=['C1'])
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['gate_status'], 'HOLD')
        self.assertTrue(any('C1: DECISIVE claim has no required_for_main_claim=TRUE' in b for b in rep['blocking_items']))

    def test_decisive_missing_mechanism_rejected(self):
        broken = VALID_LEDGER.replace(
            '- mechanism: Convexity forces the maximum onto the endpoints.\n', ''
        )
        p = self.write('LEDGER_PUBLIC.md', broken)
        rep = ledger_check.check_public_ledger(p)
        self.assertTrue(any('mechanism' in e for e in rep['errors']))

    def test_undefined_setting_and_claim_references_rejected(self):
        broken = VALID_LEDGER.replace('truth_conditions: S1;', 'truth_conditions: S9;').replace(
            '- from: C1', '- from: C9'
        )
        p = self.write('LEDGER_PUBLIC.md', broken)
        rep = ledger_check.check_public_ledger(p)
        self.assertTrue(any('undefined shared setting "S9"' in e for e in rep['errors']))
        self.assertTrue(any('undefined claim "C9"' in e for e in rep['errors']))

    def test_checks_csv_gate_computation(self):
        hold_csv = self.write(
            'checks_hold.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            'C1,CRITICAL,TRUE,CHK1,Main proof,PASS\n'
            'C1,MAJOR,TRUE,CHK2,Boundary check,NOT_CHECKED\n',
        )
        rep = ledger_check.check_checks_csv(hold_csv, known_claims={'C1'})
        self.assertEqual(rep['gate_status'], 'HOLD')
        self.assertEqual(len(rep['blocking_items']), 1)

        cond_csv = self.write(
            'checks_cond.csv',
            'claim_id,criticality,required_for_main_claim,check_id,applicability_reason,check_status\n'
            'C1,CRITICAL,TRUE,CHK1,Main proof,PASS\n'
            'C1,MINOR,FALSE,CHK2,Caption check,NOT_CHECKED\n',
        )
        rep2 = ledger_check.check_checks_csv(cond_csv, known_claims={'C1'})
        self.assertEqual(rep2['gate_status'], 'CONDITIONAL')

    def test_bundled_examples_pass(self):
        quad = REPO_ROOT / 'skills/science-ledger/examples/quadratic_demo_LEDGER_PUBLIC.md'
        self.assertEqual(ledger_check.check_public_ledger(quad)['errors'], [])

        heat_dir = REPO_ROOT / 'examples/heat_demo'
        heat_rep = ledger_check.check_public_ledger(heat_dir / 'LEDGER_PUBLIC.md')
        self.assertEqual(heat_rep['errors'], [])
        checks_rep = ledger_check.check_checks_csv(
            heat_dir / 'checks.csv', known_claims=set(heat_rep['claims'])
        )
        self.assertEqual(checks_rep['errors'], [])
        self.assertEqual(checks_rep['gate_status'], 'PASS (scope-limited)')


if __name__ == '__main__':
    unittest.main()
