"""Check literature evidence matrix provenance fields (not underlying scientific truth).

Exit codes:
  0  structure valid, no UNRESOLVED rows, no version_review items, and every target claim has direct evidence
  1  structure valid, but UNRESOLVED rows, version_review items, or missing direct evidence remain
  2  invalid claim IDs, CSV/inventory format error or evidence-level conflict
"""
import argparse
import csv
import json
from pathlib import Path
import sys

FIELDS = 'claim_id source_id version source level locator assumptions conclusion relation reason'.split()
INVENTORY_FIELDS = ['source_id', 'version', 'source', 'level', 'use']
DIRECT = {'FULL', 'SECTION'}
LEVELS = DIRECT | {'ABSTRACT', 'SECONDARY', 'METADATA', 'UNAVAILABLE'}
RELATIONS = {'COVERS', 'PARTIAL', 'INCOMPARABLE', 'CONTRADICTS', 'UNRESOLVED'}
INVENTORY_USES = {'CURRENT', 'SUPERSEDED', 'UNVERIFIED'}


def inventory_records(path):
    """Index the supplied per-version reading log without inferring DOI identity."""
    records = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        try:
            raw_header = next(reader)
        except StopIteration as exc:
            raise ValueError('empty reading inventory') from exc
        header = [h.strip() for h in raw_header]
        if sorted(header) != sorted(INVENTORY_FIELDS):
            raise ValueError('invalid inventory header')
        for line_no, raw_row in enumerate(reader, start=2):
            if not any(cell.strip() for cell in raw_row):
                continue
            if len(raw_row) != len(header):
                raise ValueError('incomplete inventory row ' + str(line_no))
            row = {k: v.strip() for k, v in zip(header, raw_row)}
            if any(not row[k] for k in INVENTORY_FIELDS):
                raise ValueError('incomplete inventory row ' + str(line_no))
            sid, ver, src, level, use = (row[k] for k in INVENTORY_FIELDS)
            key = (sid, ver, src)
            if key in records or level not in LEVELS or use not in INVENTORY_USES:
                raise ValueError('duplicate or invalid inventory record ' + str(line_no))
            records[key] = (level, use)
    if not records:
        raise ValueError('empty reading inventory')
    return records


def audit(path, claims=None, inventory=None):
    log = inventory_records(inventory) if inventory is not None else None
    matched = set()
    review = []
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
            eligible = True
            if log is not None:
                source_key = (sid, version, row['source'])
                rec = log.get(source_key)
                if rec is None:
                    row_errors.append([line_no, 'source/version missing from inventory', list(source_key)])
                    eligible = False
                else:
                    matched.add(source_key)
                    read_level, use = rec
                    if read_level != level and not (read_level == 'FULL' and level == 'SECTION'):
                        row_errors.append([line_no, 'evidence level inconsistent with reading log', level, read_level])
                        eligible = False
                    if use != 'CURRENT':
                        review.append([line_no, use, list(key)])
                        eligible = False
            if row_errors:
                errors.extend(row_errors)
            else:
                if level in DIRECT and eligible:
                    direct.add(cid)
                if rel == 'UNRESOLVED':
                    pending.append(list(key))

    if not seen:
        errors.append('no source rows')
    if target_claims is not None and (found - target_claims):
        errors.append(['unexpected claims', sorted(found - target_claims)])
    expected = target_claims if target_claims is not None else found
    gaps = sorted(expected - direct)
    result = {
        'errors': errors,
        'unresolved': pending,
        'without_direct_evidence': gaps,
        'distinct_works': len({s for _, s, _ in seen}),
        'distinct_records': len(seen),
    }
    if log is not None:
        result.update({
            'version_review': review,
            'inventory_records': len(log),
            'inventory_works': len({s for s, _, _ in log}),
            'inventory_versions': len({(s, v) for s, v, _ in log}),
            'unused_inventory': [list(k) for k in sorted(set(log) - matched)],
        })
    return result


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('matrix', type=Path)
    parser.add_argument('--claims', nargs='+', action='extend',
                        help='Target claim IDs. Repeated groups are combined and IDs must be unique.')
    parser.add_argument('--inventory', type=Path, help='Optional independent per-version reading log CSV.')
    args = parser.parse_args()
    try:
        result = audit(args.matrix, args.claims, args.inventory)
    except (OSError, csv.Error, ValueError) as exc:
        print(json.dumps({'errors': [str(exc)]}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result['errors']:
        return 2
    return int(bool(result['unresolved'] or result['without_direct_evidence'] or result.get('version_review')))


if __name__ == '__main__':
    raise SystemExit(main())
