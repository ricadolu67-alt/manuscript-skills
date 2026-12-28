"""Conservative decimal interval comparisons with evidence pointers. Read-only.

Exit codes:
  0  all listed relations hold (and expected_ids matches if provided)
  1  at least one relation is disproved
  2  invalid input or expected_ids coverage mismatch
  3  no relation disproved, but at least one remains INCONCLUSIVE
"""
import argparse
from decimal import Decimal, InvalidOperation
import importlib.util
import json
from pathlib import Path
import sys


def _load_compare_values():
    mod = sys.modules.get('compare_values')
    if mod is not None:
        return mod
    path = Path(__file__).resolve().with_name('compare_values.py')
    spec = importlib.util.spec_from_file_location('compare_values', path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['compare_values'] = mod
    spec.loader.exec_module(mod)
    return mod


_cv = _load_compare_values()
number, unique = _cv.number, _cv.unique


def label(x):
    if not isinstance(x, str) or not x.strip() or x != x.strip():
        raise ValueError('expected nonempty ID or source location')
    return x


def bounds(obj):
    if not isinstance(obj, dict):
        raise ValueError('operand must be an object')
    label(obj['at'])
    keys = set(obj) - {'at'}
    if keys == {'lo', 'hi'}:
        lo, hi = number(obj['lo']), number(obj['hi'])
        if lo > hi:
            raise ValueError('reversed interval')
        return lo, hi
    if keys not in ({'value'}, {'value', 'nearest_step'}):
        raise ValueError('specify value with optional nearest_step or lo and hi')
    mid = number(obj['value'])
    step = number(obj.get('nearest_step', '0'))
    if 'nearest_step' in obj and (step <= 0 or mid % step):
        raise ValueError('display must be on the stated positive rounding grid')
    return mid - step / 2, mid + step / 2


def relation(left, op, right):
    a, b = left
    c, d = right
    if op in ('>', '>='):
        return relation(right, op.replace('>', '<'), left)
    if op == '<':
        yes, no = b < c, a >= d
    elif op == '<=':
        yes, no = b <= c, a > d
    elif op == '==':
        yes, no = a == b == c == d, b < c or d < a
    else:
        raise ValueError('unsupported comparison')
    return 'PASS' if yes else 'FAIL' if no else 'INCONCLUSIVE'


def evaluate(doc):
    if not isinstance(doc, dict) or (doc.keys() - {'checks', 'expected_ids'}):
        raise ValueError('invalid fields')
    checks = doc['checks']
    if not isinstance(checks, list) or not checks:
        raise ValueError('checks must be a nonempty list')
    seen, results = set(), []
    for item in checks:
        if not isinstance(item, dict) or set(item) != {'id', 'left', 'right', 'op'}:
            raise ValueError('invalid check')
        key = label(item['id'])
        if key in seen:
            raise ValueError('duplicate id ' + key)
        seen.add(key)
        left_iv, right_iv = bounds(item['left']), bounds(item['right'])
        status = relation(left_iv, item['op'], right_iv)
        results.append({
            'id': key,
            'op': item['op'],
            'status': status,
            'left_at': item['left']['at'],
            'right_at': item['right']['at'],
            'left': [str(left_iv[0]), str(left_iv[1])],
            'right': [str(right_iv[0]), str(right_iv[1])],
        })
    coverage, missing, extra = 'UNKNOWN', None, None
    if 'expected_ids' in doc:
        ids = doc['expected_ids']
        if not isinstance(ids, list) or len(set(map(label, ids))) != len(ids):
            raise ValueError('invalid expected_ids')
        missing, extra = sorted(set(ids) - seen), sorted(seen - set(ids))
        coverage = 'MISMATCH' if missing or extra else 'COMPLETE'
    states = {r['status'] for r in results}
    code = 2 if coverage == 'MISMATCH' else 1 if 'FAIL' in states else 3 if 'INCONCLUSIVE' in states else 0
    return {
        'coverage': coverage,
        'missing': missing,
        'extra': extra,
        'results': results,
    }, code


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    data = parser.parse_args()
    try:
        doc = json.loads(
            data.input.read_text('utf-8-sig'),
            object_pairs_hook=unique,
            parse_float=Decimal,
            parse_int=Decimal,
        )
        out, code = evaluate(doc)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, InvalidOperation, KeyError) as exc:
        print('INVALID:', exc, file=sys.stderr)
        code = 2
    return code


if __name__ == '__main__':
    raise SystemExit(main())
