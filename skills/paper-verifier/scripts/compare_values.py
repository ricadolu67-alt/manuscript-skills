"""Exact decimal scalar checks using rational arithmetic.

Exit codes:
  0  all checks passed (and required coverage matched)
  1  at least one check failed
  2  invalid JSON, malformed check specification, or required coverage mismatch
"""
import argparse
from decimal import Context, Decimal, InvalidOperation
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

ALLOWED_ROW_KEYS = {'id', 'reference', 'actual', 'atol', 'rtol', 'op'}
REQUIRED_ROW_KEYS = ('id', 'reference', 'actual', 'op')


def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError('duplicate key ' + k)
        obj[k] = v
    return obj


def number(x):
    if not isinstance(x, (Decimal, str)):
        raise ValueError('expected decimal')
    # Decimal strips underscores even in malformed strings such as "1_.0".
    if isinstance(x, str) and re.search(r'(?<!\d)_|_(?!\d)', x):
        raise ValueError('decimal separators "_" must appear between digits')
    d = Decimal(x)
    if not d.is_finite() or abs(d.as_tuple().exponent) > 1000 or len(d.as_tuple().digits) > 500:
        raise ValueError('nonfinite or unsupported decimal size')
    return Fraction(d)


def _approx_decimal(frac):
    """Round for display without passing through the limited range of float."""
    ctx = Context(prec=12)
    value = ctx.normalize(ctx.divide(frac.numerator, frac.denominator))
    return format(value, 'f' if -4 <= value.adjusted() < ctx.prec else 'e')


def evaluate(data, require_complete=False):
    if not isinstance(data, dict) or (data.keys() - {'checks', 'expected_ids'}):
        raise ValueError('unexpected top-level fields')
    if 'checks' not in data:
        raise ValueError('missing top-level "checks" list')
    checks = data['checks']
    if not isinstance(checks, list) or not checks:
        raise ValueError('empty or malformed checks')
    results, seen = [], set()
    for idx, row in enumerate(checks):
        if not isinstance(row, dict) or (row.keys() - ALLOWED_ROW_KEYS):
            raise ValueError(f'row {idx}: invalid check fields')
        missing = [k for k in REQUIRED_ROW_KEYS if k not in row]
        if missing:
            raise ValueError(f'row {idx}: missing required fields {missing}')
        key = row['id']
        if not isinstance(key, str) or not key.strip() or key.strip() != key or key in seen:
            raise ValueError(f'row {idx}: invalid or duplicate id')
        seen.add(key)
        ref, obs = number(row['reference']), number(row['actual'])
        a, r = number(row.get('atol', '0')), number(row.get('rtol', '0'))
        op = row['op']
        if op not in ('<', '<=') or min(a, r) < 0 or not ({'atol', 'rtol'} & row.keys()):
            raise ValueError(key + ': specify nonnegative tolerance and < or <=')
        if ref == 0 and 'atol' not in row:
            raise ValueError(key + ': zero reference requires explicit atol')
        delta, limit = abs(obs - ref), a + r * abs(ref)
        passed = delta < limit if op == '<' else delta <= limit
        rel = (delta / abs(ref)) if ref else None
        results.append({
            'id': key,
            'reference': str(row['reference']),
            'actual': str(row['actual']),
            'atol': str(a),
            'rtol': str(r),
            'absolute_error': str(delta),
            'absolute_error_approx': _approx_decimal(delta),
            'relative_error': str(rel) if rel is not None else None,
            'relative_error_approx': _approx_decimal(rel) if rel is not None else None,
            'op': op,
            'limit': str(limit),
            'status': 'PASS' if passed else 'FAIL',
        })
    ids = data.get('expected_ids')
    if 'expected_ids' in data:
        if (
            not isinstance(ids, list)
            or any(not isinstance(i, str) or not i or i.strip() != i for i in ids)
            or len(set(ids)) != len(ids)
        ):
            raise ValueError('invalid or duplicate expected id')
        expected = set(ids)
        missing_ids, extra_ids = sorted(expected - seen), sorted(seen - expected)
        coverage = 'MISMATCH' if missing_ids or extra_ids else 'COMPLETE'
    else:
        coverage, missing_ids, extra_ids = 'UNKNOWN', None, None
    invalid = coverage == 'MISMATCH' or (require_complete and coverage == 'UNKNOWN')
    failed = sum(v['status'] == 'FAIL' for v in results)
    code = 2 if invalid else int(bool(failed))
    report = {
        'coverage': coverage,
        'expected': len(ids) if ids is not None else None,
        'checked': len(results),
        'missing': missing_ids,
        'extra': extra_ids,
        'failed': failed,
        'results': results,
    }
    return report, code


def coverage_error(report):
    if report['coverage'] == 'UNKNOWN':
        return 'expected_ids required for complete coverage'
    return (
        'expected_ids coverage mismatch: missing='
        + repr(report['missing'])
        + ' extra='
        + repr(report['extra'])
    )


def compare(data):
    """Legacy API returns rows, raising ValueError for invalid coverage."""
    report, code = evaluate(data)
    if code == 2:
        raise ValueError(coverage_error(report))
    return report['results']


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--summary', action='store_true', help='report coverage and rows as JSON')
    parser.add_argument('--require-complete', action='store_true', help='require a matching expected_ids list')
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(
            args.input.read_text(encoding='utf-8-sig'),
            object_pairs_hook=unique,
            parse_float=Decimal,
            parse_int=Decimal,
        )
        report, code = evaluate(payload, args.require_complete)
        if code == 2:
            print('INVALID:', coverage_error(report), file=sys.stderr)
        elif report['coverage'] == 'UNKNOWN':
            print('Coverage UNKNOWN: supplied rows only (no expected_ids).', file=sys.stderr)
        if args.summary or code != 2:
            print(json.dumps(report if args.summary else report['results'], ensure_ascii=False, indent=2))
        return code
    except (OSError, ValueError, InvalidOperation, KeyError, TypeError) as exc:
        print('INVALID:', exc, file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
