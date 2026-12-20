"""Deterministic contract checker for LEDGER_PUBLIC.md and checks.csv.

Usage:
  python -I ledger_check.py LEDGER_PUBLIC.md [--checks checks.csv] [--json]

Checks:
  1. Public/internal isolation (no internal check status, logs, or local paths).
  2. Header and section structure (P1, P2, P3).
  3. Per-claim schema completeness and valid enums (role, assertion, story_role).
  4. Cross-reference closure (S# in truth_conditions; C# in P4/P5).
  5. Optional checks.csv enum integrity, claim/DECISIVE coverage, CRITICAL consistency,
     and deterministic gate_status summary.

This script separates contract_status (schema & isolation check) from
computed_gate_status (mechanical aggregation of checks.csv). Neither constitutes
independent scientific verification or submission approval.
"""

import argparse
import csv
import io
import json
from pathlib import Path
import re
import sys

VALID_ROLES = {'DECISIVE', 'SUPPORTING', 'EXTENSION', 'CLASSICAL'}
VALID_ASSERTIONS = {'ESTABLISHED', 'CONDITIONAL', 'NUMERICAL', 'CONJECTURED'}
VALID_STORY_ROLES = {'setup', 'payoff', 'aside'}
REQUIRED_CLAIM_FIELDS = (
    'role', 'statement', 'basis', 'assertion', 'truth_conditions',
    'reader_condition', 'evidence', 'prior_work', 'do_not_say', 'story_role',
)
DECISIVE_EXTRA_FIELDS = ('plain_reading', 'mechanism')

VALID_CRITICALITY = {'CRITICAL', 'MAJOR', 'MINOR'}
VALID_REQUIRED = {'TRUE', 'FALSE', 'UNKNOWN'}
VALID_CHECK_STATUS = {
    'PASS', 'FAIL', 'INCONCLUSIVE', 'NOT_CHECKED', 'UNAVAILABLE', 'NOT_APPLICABLE',
}
BLOCKING_STATUSES = {'FAIL', 'INCONCLUSIVE', 'NOT_CHECKED', 'UNAVAILABLE'}

INTERNAL_LEAK_PATTERNS = [
    (r'\b(?:NOT_CHECKED|UNAVAILABLE|INCONCLUSIVE|SCIENCE_REVIEW_PASS)\b',
     'internal verification status enum'),
    (r'\b(?:check_status|gate_status)\s*[:=]',
     'internal status field'),
    (r'\b(?:LEDGER_INTERNAL(?:\.md)?|checks\.csv|claim_evidence_matrix\.csv)\b',
     'internal ledger filename'),
    (r'(?:\b[A-Za-z]:[/\\]|(?<![A-Za-z0-9_])/(?:Users|home)/[^/\s]+/)',
     'local absolute path'),
]


def _normalize_id(raw):
    m = re.fullmatch(r'([CSI])0*(\d+)', raw.strip())
    return f'{m.group(1)}{int(m.group(2))}' if m else raw.strip()


def _parse_sections(text):
    """Split markdown into level-2 sections keyed by P# prefix when present."""
    sections = {}
    preamble_lines = []
    current = None
    buf = []
    for line in text.splitlines():
        m = re.match(r'^##\s+(P\d+)\b', line)
        if m:
            if current is None:
                preamble_lines = buf
            else:
                sections[current] = '\n'.join(buf)
            current = m.group(1)
            buf = [line]
        else:
            buf.append(line)
    if current is None:
        preamble_lines = buf
    else:
        sections[current] = '\n'.join(buf)
    return '\n'.join(preamble_lines), sections


def _parse_bullets(block):
    fields = {}
    last_key = None
    for line in block.splitlines():
        m = re.match(r'^\s*-\s*([A-Za-z0-9_]+)\s*:\s*(.*)$', line)
        if m:
            key = m.group(1).strip()
            fields[key] = m.group(2).strip()
            last_key = key
        elif last_key and re.match(r'^\s{2,}\S', line):
            fields[last_key] = (fields[last_key] + ' ' + line.strip()).strip()
    return fields


def _parse_level3_blocks(section_text, prefix):
    blocks = []
    current_id = None
    current_title = ''
    buf = []
    pattern = re.compile(rf'^###\s+({prefix}\d+)\b(.*)$')
    for line in section_text.splitlines():
        m = pattern.match(line)
        if m:
            if current_id is not None:
                blocks.append((current_id, current_title, '\n'.join(buf)))
            current_id = m.group(1)
            current_title = m.group(2).strip()
            buf = []
        elif current_id is not None:
            buf.append(line)
    if current_id is not None:
        blocks.append((current_id, current_title, '\n'.join(buf)))
    return blocks


def check_public_ledger(path):
    """Validate LEDGER_PUBLIC.md and return a structured report dict."""
    text = Path(path).read_text(encoding='utf-8')
    errors = []
    warnings = []

    for pat, label in INTERNAL_LEAK_PATTERNS:
        for m in re.finditer(pat, text):
            line_no = text[:m.start()].count('\n') + 1
            errors.append(f'line {line_no}: internal leak ({label}): {m.group(0)!r}')

    preamble, sections = _parse_sections(text)
    header = _parse_bullets(preamble)
    for key in ('ledger_version', 'source_versions', 'date'):
        if not header.get(key):
            warnings.append(f'P0 header missing or empty field: {key}')

    for req_sec in ('P1', 'P2', 'P3'):
        if req_sec not in sections:
            errors.append(f'missing required section: {req_sec}')

    if 'P1' in sections:
        p1 = _parse_bullets(sections['P1'])
        for key in ('core_contribution', 'reader_change'):
            if not p1.get(key):
                errors.append(f'P1 missing or empty field: {key}')

    shared_ids = set()
    if 'P2' in sections:
        for line in sections['P2'].splitlines():
            m = re.match(r'^\s*(?:-\s*|###\s+)(S\d+)\b', line)
            if m:
                sid = _normalize_id(m.group(1))
                if sid in shared_ids:
                    errors.append(f'P2 duplicate shared setting ID: {m.group(1)}')
                shared_ids.add(sid)

    claims = {}
    decisive_ids = []
    if 'P3' in sections:
        blocks = _parse_level3_blocks(sections['P3'], 'C')
        if not blocks:
            errors.append('P3 contains no claim blocks (expected headings like "### C1 ...")')
        for cid_raw, _, body in blocks:
            cid = _normalize_id(cid_raw)
            if cid in claims:
                errors.append(f'P3 duplicate claim ID: {cid_raw}')
            fields = _parse_bullets(body)
            claims[cid] = fields

            for req in REQUIRED_CLAIM_FIELDS:
                if not fields.get(req):
                    errors.append(f'{cid_raw}: missing or empty field "{req}"')

            role = fields.get('role', '').strip()
            if role and role not in VALID_ROLES:
                errors.append(f'{cid_raw}: invalid role "{role}" (expected one of {sorted(VALID_ROLES)})')
            if role == 'DECISIVE':
                decisive_ids.append(cid)
                for extra in DECISIVE_EXTRA_FIELDS:
                    val = fields.get(extra, '').strip()
                    if not val or val.lower() == 'none':
                        errors.append(f'{cid_raw}: DECISIVE claim requires non-empty "{extra}"')

            assertion = fields.get('assertion', '').strip()
            if assertion and assertion not in VALID_ASSERTIONS:
                errors.append(
                    f'{cid_raw}: invalid assertion "{assertion}" (expected one of {sorted(VALID_ASSERTIONS)})'
                )

            story_role = fields.get('story_role', '').strip()
            if story_role and story_role not in VALID_STORY_ROLES:
                errors.append(
                    f'{cid_raw}: invalid story_role "{story_role}" (expected one of {sorted(VALID_STORY_ROLES)})'
                )

            tc = fields.get('truth_conditions', '')
            for ref in re.findall(r'\bS\d+\b', tc):
                if _normalize_id(ref) not in shared_ids:
                    errors.append(f'{cid_raw}: truth_conditions references undefined shared setting "{ref}"')

    implications = []
    if 'P4' in sections:
        for iid_raw, _, body in _parse_level3_blocks(sections['P4'], 'I'):
            fields = _parse_bullets(body)
            implications.append(iid_raw)
            for req in ('statement', 'from', 'regime', 'why_it_matters'):
                if not fields.get(req):
                    errors.append(f'P4 {iid_raw}: missing or empty field "{req}"')
            for ref in re.findall(r'\bC\d+\b', fields.get('from', '')):
                if _normalize_id(ref) not in claims:
                    errors.append(f'P4 {iid_raw}: "from" references undefined claim "{ref}"')

    if 'P5' in sections:
        for ref in re.findall(r'\bC\d+\b', sections['P5']):
            if _normalize_id(ref) not in claims:
                errors.append(f'P5: references undefined claim "{ref}"')
        for ref in re.findall(r'\bS\d+\b', sections['P5']):
            if _normalize_id(ref) not in shared_ids:
                errors.append(f'P5: references undefined shared setting "{ref}"')

    return {
        'ledger_path': str(path),
        'ledger_version': header.get('ledger_version', ''),
        'shared_settings': sorted(shared_ids),
        'claims': sorted(claims.keys()),
        'decisive_claims': decisive_ids,
        'implications': implications,
        'errors': errors,
        'warnings': warnings,
    }


def check_checks_csv(path, known_claims=None, decisive_claims=None):
    """Validate checks.csv and compute deterministic gate_status."""
    raw = Path(path).read_text(encoding='utf-8')
    rows = list(csv.reader(io.StringIO(raw)))
    errors = []
    warnings = []
    if not rows:
        return {
            'checks_path': str(path),
            'row_count': 0,
            'gate_status': 'HOLD',
            'blocking_items': [],
            'noncritical_pending': [],
            'errors': ['checks.csv is empty'],
            'warnings': [],
        }

    header = [h.strip() for h in rows[0]]
    seen_cols = set()
    dup_cols = []
    for col in header:
        if not col:
            errors.append('checks.csv contains an empty column header')
        elif col in seen_cols and col not in dup_cols:
            dup_cols.append(col)
        seen_cols.add(col)
    for col in dup_cols:
        errors.append(f'checks.csv contains duplicate column header: {col}')
    required_cols = ('claim_id', 'criticality', 'required_for_main_claim', 'check_id', 'check_status')
    for col in required_cols:
        if col not in header:
            errors.append(f'checks.csv missing required column: {col}')
    if errors:
        return {
            'checks_path': str(path),
            'row_count': len(rows) - 1,
            'gate_status': 'HOLD',
            'blocking_items': [],
            'noncritical_pending': [],
            'errors': errors,
            'warnings': warnings,
        }

    idx = {name: i for i, name in enumerate(header)}
    data_rows = [r for r in rows[1:] if any(cell.strip() for cell in r)]
    blocking = []
    noncritical_pending = []
    required_covered_claims = set()
    substantive_done = False

    for lineno, row in enumerate(data_rows, start=2):
        if len(row) != len(header):
            errors.append(f'checks.csv row {lineno}: expected {len(header)} columns, got {len(row)}')
            continue
        cid = row[idx['claim_id']].strip()
        crit = row[idx['criticality']].strip()
        req = row[idx['required_for_main_claim']].strip()
        chk_id = row[idx['check_id']].strip()
        status = row[idx['check_status']].strip()
        app_reason = row[idx['applicability_reason']].strip() if 'applicability_reason' in idx else ''
        label = f'{cid or "<blank>"}/{chk_id or "<blank>"}'

        if not cid:
            errors.append(f'checks.csv row {lineno}: missing claim_id')
        if not chk_id:
            errors.append(f'checks.csv row {lineno} ({label}): missing check_id')
        if crit not in VALID_CRITICALITY:
            errors.append(f'checks.csv row {lineno} ({label}): invalid criticality "{crit}"')
        if req not in VALID_REQUIRED:
            errors.append(f'checks.csv row {lineno} ({label}): invalid required_for_main_claim "{req}"')
        if status not in VALID_CHECK_STATUS:
            errors.append(f'checks.csv row {lineno} ({label}): invalid check_status "{status}"')
        if status == 'NOT_APPLICABLE' and not app_reason:
            errors.append(f'checks.csv row {lineno} ({label}): NOT_APPLICABLE requires applicability_reason')
        if crit == 'CRITICAL' and req == 'FALSE':
            errors.append(
                f'checks.csv row {lineno} ({label}): CRITICAL check cannot be marked required_for_main_claim=FALSE'
            )

        norm_cid = _normalize_id(cid) if cid else ''
        if norm_cid:
            if req == 'TRUE':
                required_covered_claims.add(norm_cid)
            if known_claims is not None and norm_cid not in known_claims:
                errors.append(f'checks.csv row {lineno}: claim_id "{cid}" does not exist in LEDGER_PUBLIC.md')

        if status != 'NOT_CHECKED':
            substantive_done = True

        if crit == 'CRITICAL' and status in BLOCKING_STATUSES:
            blocking.append(f'{label}: criticality=CRITICAL, status={status}')
        elif req == 'TRUE' and status in BLOCKING_STATUSES:
            blocking.append(f'{label}: required=TRUE, status={status}')
        elif req == 'UNKNOWN' and status != 'NOT_APPLICABLE':
            blocking.append(f'{label}: required=UNKNOWN, status={status}')
        elif req == 'FALSE' and status in BLOCKING_STATUSES:
            noncritical_pending.append(f'{label}: required=FALSE, status={status}')

    if decisive_claims:
        for dcid in decisive_claims:
            if _normalize_id(dcid) not in required_covered_claims:
                blocking.append(
                    f'{dcid}: DECISIVE claim has no required_for_main_claim=TRUE check record in checks.csv'
                )

    if errors or blocking:
        gate = 'HOLD'
    elif not data_rows or not substantive_done:
        gate = 'NOT_ASSESSED'
    elif noncritical_pending:
        gate = 'CONDITIONAL'
    else:
        gate = 'PASS (scope-limited)'

    return {
        'checks_path': str(path),
        'row_count': len(data_rows),
        'gate_status': gate,
        'blocking_items': blocking,
        'noncritical_pending': noncritical_pending,
        'errors': errors,
        'warnings': warnings,
    }


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Validate LEDGER_PUBLIC.md and optional checks.csv.')
    ap.add_argument('ledger', type=Path, help='Path to LEDGER_PUBLIC.md')
    ap.add_argument('--checks', type=Path, help='Optional path to checks.csv')
    ap.add_argument('--json', action='store_true', help='Print structured JSON report')
    args = ap.parse_args()

    ledger_rep = check_public_ledger(args.ledger)
    checks_rep = None
    if args.checks:
        checks_rep = check_checks_csv(
            args.checks,
            known_claims=set(ledger_rep['claims']),
            decisive_claims=ledger_rep['decisive_claims'],
        )

    all_errors = list(ledger_rep['errors']) + (checks_rep['errors'] if checks_rep else [])
    all_warnings = list(ledger_rep['warnings']) + (checks_rep['warnings'] if checks_rep else [])
    contract_status = 'FAIL' if all_errors else 'PASS'

    if args.json:
        payload = {
            'contract_status': contract_status,
            'computed_gate_status': checks_rep['gate_status'] if checks_rep else None,
            'ledger': ledger_rep,
            'checks': checks_rep,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 1 if all_errors else 0

    print(f'== Ledger contract check: {args.ledger}')
    print(
        f'version={ledger_rep["ledger_version"] or "(none)"} | '
        f'settings={len(ledger_rep["shared_settings"])} | '
        f'claims={len(ledger_rep["claims"])} (DECISIVE={len(ledger_rep["decisive_claims"])}) | '
        f'implications={len(ledger_rep["implications"])}'
    )
    print(f'contract_status: {contract_status}')
    if checks_rep:
        print(
            f'checks.csv rows={checks_rep["row_count"]} | '
            f'computed_gate_status: {checks_rep["gate_status"]}'
        )
        for b in checks_rep['blocking_items']:
            print(f'  BLOCKING: {b}')
        for p in checks_rep.get('noncritical_pending', []):
            print(f'  PENDING (non-critical): {p}')
    for w in all_warnings:
        print(f'WARNING: {w}')
    for e in all_errors:
        print(f'ERROR: {e}')
    if not all_errors:
        print('Scope: deterministic schema/isolation check only; contract PASS is not scientific acceptance.')
    return 1 if all_errors else 0


if __name__ == '__main__':
    sys.exit(main())
