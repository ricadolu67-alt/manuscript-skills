"""Check literature evidence matrix provenance fields (not underlying scientific truth).

Exit codes:
  0  structure valid, no UNRESOLVED rows, and every target claim has direct evidence
  1  structure valid, but UNRESOLVED rows or missing direct evidence remain
  2  invalid claim IDs, CSV format error or evidence-level conflict
"""
import argparse
import csv
import json
from pathlib import Path
import sys

FIELDS = 'claim_id source_id version source level locator assumptions conclusion relation reason'.split()
DIRECT = {'FULL', 'SECTION'}
LEVELS = DIRECT | {'ABSTRACT', 'SECONDARY', 'METADATA', 'UNAVAILABLE'}
RELATIONS = {'COVERS', 'PARTIAL', 'INCOMPARABLE', 'CONTRADICTS', 'UNRESOLVED'}


def audit(path, claims=None):
    errors, pending = [], []
    seen, direct, found = set(), set(), set()
    target_claims = None
    if claims is not None:
        cleaned = [c.strip() for c in claims if c.strip()]
        if len(cleaned) != len(claims) or len(set(cleaned)) != len(cleaned):
            raise ValueError('blank or duplicate claim IDs in --claims')
        target_claims = set(cleaned)

    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        try:
            raw_header = next(reader)
        except StopIteration as exc:
            raise ValueError('empty CSV file') from exc
        header = [h.strip() for h in raw_header]
        if sorted(header) != sorted(FIELDS):
            raise ValueError('missing, unknown or duplicate CSV columns')

        for line_no, raw_row in enumerate(reader, start=2):
            if not any(cell.strip() for cell in raw_row):
                continue
            if len(raw_row) != len(header):
                errors.append([line_no, 'wrong number of fields'])
                continue
            row = {k: v.strip() for k, v in zip(header, raw_row)}
            cid, sid, version, level, rel = (
                row[k] for k in ('claim_id', 'source_id', 'version', 'level', 'relation')
            )
            row_errors = []
            required = {'claim_id', 'source_id', 'version', 'source', 'reason'}
            if level in DIRECT:
                required.add('locator')
            if rel != 'UNRESOLVED':
                required.update(('assumptions', 'conclusion'))
            missing = sorted(k for k in required if not row[k])
            if missing:
                row_errors.append([line_no, 'empty fields', missing])
            if level not in LEVELS or rel not in RELATIONS:
                row_errors.append([line_no, 'unknown evidence level or relation'])
            if level not in DIRECT and rel != 'UNRESOLVED':
                row_errors.append([line_no, 'relation needs direct evidence'])
            key = (cid, sid, version)
            if key in seen:
                row_errors.append([line_no, 'duplicate claim/source/version', list(key)])
            seen.add(key)
            if cid:
                found.add(cid)
            if row_errors:
                errors.extend(row_errors)
            else:
                if level in DIRECT:
                    direct.add(cid)
                if rel == 'UNRESOLVED':
                    pending.append(list(key))

    if not seen:
        errors.append('no source rows')
    if target_claims is not None and (found - target_claims):
        errors.append(['unexpected claims', sorted(found - target_claims)])
    expected = target_claims if target_claims is not None else found
    gaps = sorted(expected - direct)
    return {
        'errors': errors,
        'unresolved': pending,
        'without_direct_evidence': gaps,
        'distinct_works': len({s for _, s, _ in seen}),
        'distinct_records': len(seen),
    }


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('matrix', type=Path)
    parser.add_argument('--claims', nargs='+', action='extend',
                        help='Target claim IDs. Repeated groups are combined and IDs must be unique.')
    args = parser.parse_args()
    try:
        result = audit(args.matrix, args.claims)
    except (OSError, csv.Error, ValueError) as exc:
        print(json.dumps({'errors': [str(exc)]}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result['errors']:
        return 2
    return int(bool(result['unresolved'] or result['without_direct_evidence']))


if __name__ == '__main__':
    raise SystemExit(main())
