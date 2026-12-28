"""Unit tests for skills/paper-literature/scripts/audit_matrix.py."""

import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'audit_matrix',
    REPO_ROOT / 'skills/paper-literature/scripts/audit_matrix.py',
)
audit_matrix = importlib.util.module_from_spec(SPEC)
sys.modules['audit_matrix'] = audit_matrix
SPEC.loader.exec_module(audit_matrix)


HEADER = 'claim_id,source_id,version,source,level,locator,assumptions,conclusion,relation,reason\n'


class AuditMatrixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, content):
        p = self.dir / name
        p.write_text(content, encoding='utf-8', newline='\n')
        return p

    def test_bundled_heat_demo_matrix_passes(self):
        p = REPO_ROOT / 'examples/heat_demo/literature_matrix.csv'
        rep = audit_matrix.audit(p, claims=['C1', 'C2'])
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['unresolved'], [])
        self.assertEqual(rep['without_direct_evidence'], [])
        self.assertEqual(rep['distinct_works'], 1)
        self.assertEqual(rep['distinct_records'], 2)

    def test_demo_sources_resolve_to_simulated_sections(self):
        matrix = REPO_ROOT / 'examples/heat_demo/literature_matrix.csv'
        with matrix.open(encoding='utf-8', newline='') as stream:
            for row in csv.DictReader(stream):
                with self.subTest(claim=row['claim_id']):
                    self.assertIn('simulated', row['reason'].lower())
                    source = matrix.parent / row['source']
                    self.assertEqual(source, matrix.parent / 'README.md')
                    self.assertIn('### ' + row['locator'], source.read_text(encoding='utf-8').splitlines())

    def run_cli(self, *args):
        matrix = self.write('one.csv', HEADER + 'C1,S1,v1,x,SECTION,Thm 1,A,B,COVERS,Same result\n')
        proc = subprocess.run(
            [sys.executable, '-I', '-S', audit_matrix.__file__, str(matrix), *args],
            capture_output=True, encoding='utf-8',
        )
        return proc.returncode, json.loads(proc.stdout)

    def test_repeated_claims_keeps_earlier_targets(self):
        code, report = self.run_cli('--claims', 'C2', '--claims', 'C1')
        self.assertEqual(code, 1)
        self.assertEqual(report['without_direct_evidence'], ['C2'])

    def test_duplicate_claims_across_flags_rejected(self):
        code, report = self.run_cli('--claims', 'C1', 'C2', '--claims', 'C1')
        self.assertEqual(code, 2)
        self.assertIn('duplicate claim IDs', report['errors'][0])

    def test_non_direct_evidence_cannot_claim_non_unresolved_relation(self):
        p = self.write(
            'abstract_only.csv',
            HEADER + 'C1,SRC1,v1,doi:10.1/a,ABSTRACT,,Assump A,Conc B,COVERS,Abstract sounds similar\n',
        )
        rep = audit_matrix.audit(p, claims=['C1'])
        self.assertTrue(any('relation needs direct evidence' in str(e) for e in rep['errors']))

    def test_duplicate_record_and_header_spaces_handled(self):
        spaced_header = 'claim_id, source_id, version, source, level, locator, assumptions, conclusion, relation, reason\n'
        p = self.write(
            'dup.csv',
            spaced_header
            + 'C1,SRC1,v1,doi:10.1/a,FULL,Thm 1,A,B,PARTIAL,Differs in regime\n'
            + 'C1,SRC1,v1,doi:10.1/a,FULL,Thm 1,A,B,PARTIAL,Duplicate row\n',
        )
        rep = audit_matrix.audit(p, claims=['C1'])
        self.assertTrue(any('duplicate claim/source/version' in str(e) for e in rep['errors']))

    def test_duplicate_csv_columns_rejected(self):
        bad_header = 'claim_id,source_id,version,source,level,locator,assumptions,conclusion,relation,relation\n'
        p = self.write('bad_cols.csv', bad_header + 'C1,S1,v1,x,FULL,p1,a,b,COVERS,COVERS\n')
        with self.assertRaises(ValueError):
            audit_matrix.audit(p, claims=['C1'])

    def test_unresolved_and_missing_direct_evidence_tracked(self):
        p = self.write(
            'pending.csv',
            HEADER + 'C1,SRC1,v1,doi:10.1/a,ABSTRACT,,,,UNRESOLVED,Need full text\n',
        )
        rep = audit_matrix.audit(p, claims=['C1', 'C2'])
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['unresolved'], [['C1', 'SRC1', 'v1']])
        self.assertEqual(rep['without_direct_evidence'], ['C1', 'C2'])

    def test_invalid_row_does_not_count_as_direct_coverage(self):
        p = self.write(
            'bad_rel.csv',
            HEADER + 'C1,SRC1,v1,doi:10.1/a,SECTION,Thm 1,A,B,NOT_A_RELATION,Bad enum\n',
        )
        rep = audit_matrix.audit(p, claims=['C1'])
        self.assertTrue(rep['errors'])
        self.assertEqual(rep['without_direct_evidence'], ['C1'])

    def test_inventory_passes_on_bundled_demo_and_flags_superseded_or_mismatch(self):
        demo_dir = REPO_ROOT / 'examples/heat_demo'
        rep = audit_matrix.audit(
            demo_dir / 'literature_matrix.csv',
            claims=['C1', 'C2'],
            inventory=demo_dir / 'reading_inventory.csv',
        )
        self.assertEqual(rep['errors'], [])
        self.assertEqual(rep['version_review'], [])
        self.assertEqual(rep['without_direct_evidence'], [])
        self.assertEqual(rep['unused_inventory'], [])

        inv_sup = self.write(
            'inv_sup.csv',
            'source_id,version,source,level,use\nS1,v1,x,FULL,SUPERSEDED\n',
        )
        code, report = self.run_cli('--claims', 'C1', '--inventory', str(inv_sup))
        self.assertEqual(code, 1)
        self.assertEqual(len(report['version_review']), 1)
        self.assertEqual(report['without_direct_evidence'], ['C1'])

        inv_bad = self.write(
            'inv_bad.csv',
            'source_id,version,source,level,use\nS1,v1,x,ABSTRACT,CURRENT\n',
        )
        code2, report2 = self.run_cli('--claims', 'C1', '--inventory', str(inv_bad))
        self.assertEqual(code2, 2)
        self.assertTrue(any('inconsistent with reading log' in str(e) for e in report2['errors']))


if __name__ == '__main__':
    unittest.main()
