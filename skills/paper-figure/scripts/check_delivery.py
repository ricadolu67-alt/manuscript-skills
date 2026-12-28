"""Read-only exported figure artifact checker.

Python 3.10+ stdlib for SVG; optional PyMuPDF (fitz) for PDF and Pillow for rasters.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('expected positive finite number')
    return number


def svg_mm(length):
    m = re.fullmatch(r'(\d*\.?\d+)\s*(mm|cm|pt|in|px)?', length.strip())
    if not m:
        return None
    scale = {'mm': 1.0, 'cm': 10.0, 'pt': 25.4 / 72.0, 'in': 25.4, 'px': 25.4 / 96.0, None: 25.4 / 96.0}
    return float(m[1]) * scale[m[2]]


def font_report(doc, page, row, pattern):
    """Keep the legacy name map and report each PDF font resource separately."""
    fonts, records, seen = {}, [], set()
    row['fonts'] = fonts
    summary = row['font_embedding']
    for xref, _, kind, raw, *_ in page.get_fonts():
        name = raw.split('+')[-1]
        fonts[name] = kind
        if xref and xref in seen:
            continue
        seen.add(xref)
        status = 'unverified'
        if kind == 'Type3':
            status = 'type3'
        elif xref:
            try:
                data = doc.extract_font(xref)[3]
                if data:
                    status = 'embedded'
                elif data == b'':
                    status = 'unembedded'
            except (RuntimeError, ValueError, TypeError, IndexError):
                pass
        records.append({'xref': xref, 'name': name, 'type': kind, 'status': status})
        if status != 'embedded':
            row['errors'].append(f'PDF font {name} (xref {xref}): {status}')
        if pattern and not re.search(pattern, name, re.I):
            row['errors'].append('unexpected font ' + name)
    count = sum(r['status'] == 'embedded' for r in records)
    if not records:
        state = 'no_fonts'
    elif count == len(records):
        state = 'all_embedded'
    else:
        state = 'issues'
    summary.update(status=state, embedded=count, total=len(records), resources=records)
    return fonts


def inspect(path, a):
    errors, review = [], []
    row = {'file': str(path), 'errors': errors, 'review': review}
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        row['font_embedding'] = {'status': 'unverified'}
    try:
        with path.open('rb') as stream:
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1048576), b''):
                digest.update(block)
            row['sha256'] = digest.hexdigest()
        if suffix == '.pdf':
            try:
                import fitz
            except ModuleNotFoundError:
                errors.append('missing optional dependency PyMuPDF (install with: pip install pymupdf)')
                return row
            with fitz.open(path) as doc:
                if len(doc) != 1:
                    raise ValueError('expected a single-page figure PDF')
                page = doc[0]
                dims = [x * 25.4 / 72.0 for x in (page.rect.width, page.rect.height)]
                if dims[0] <= 0 or dims[1] <= 0:
                    raise ValueError('PDF page has non-positive dimensions')
                fonts = font_report(doc, page, row, a.font_pattern)
                spans = [
                    s for b in page.get_text('dict', flags=0)['blocks']
                    for line in b.get('lines', []) for s in line['spans']
                    if s['text'].strip()
                ]
                if not spans or not fonts:
                    review.append('no extractable vector text or fonts')
                if spans:
                    scale_w = (a.width_mm or dims[0]) / dims[0]
                    landed = min(s['size'] for s in spans) * scale_w
                    row['smallest_span_pt_at_width'] = round(landed, 2)
                    if a.min_pt and landed < a.min_pt - 0.01:
                        row['small_text_examples'] = list(dict.fromkeys(
                            s['text'][:40] for s in spans
                            if s['size'] * scale_w < a.min_pt - 0.01
                        ))[:12]
                        review.append('small text, inspect subscripts and annotations')
                ppis = []
                for item in page.get_image_info():
                    x, y, u, v, *_ = item['transform']
                    if math.hypot(x, y) and math.hypot(u, v):
                        ppis.append(min(
                            item['width'] * 72.0 / math.hypot(x, y),
                            item['height'] * 72.0 / math.hypot(u, v),
                        ))
                if ppis:
                    row['min_image_ppi_at_width'] = round(min(ppis) * dims[0] / (a.width_mm or dims[0]), 2)
                    if a.dpi and row['min_image_ppi_at_width'] < a.dpi - 1.0:
                        review.append('inspect embedded image resolution')
        elif suffix == '.svg':
            root = ET.parse(path).getroot()
            if root.tag.split('}')[-1] != 'svg':
                raise ValueError('expected svg root')
            dims = [svg_mm(root.get(k, '')) for k in ('width', 'height')]
            row['text_nodes'] = sum(
                1 for el in root.iter()
                if el.tag.split('}')[-1] == 'text' and ''.join(el.itertext()).strip()
            )
            if not row['text_nodes']:
                review.append('no SVG text nodes, check for outlined text')
            for el in root.iter():
                if el.tag.split('}')[-1] == 'image':
                    href = el.get('href') or el.get('{http://www.w3.org/1999/xlink}href', '')
                    if not href.startswith(('data:', '#')):
                        review.append('external SVG image dependency')
        elif suffix in ('.png', '.tiff', '.tif', '.jpg', '.jpeg'):
            try:
                from PIL import Image
            except ModuleNotFoundError:
                errors.append('missing optional dependency Pillow (install with: pip install pillow)')
                return row
            with Image.open(path) as im:
                im.load()
                row['pixels'] = list(im.size)
                dpi = im.info.get('dpi')
                dims = [None, None]
                if dpi and min(dpi) > 0:
                    row['dpi'] = [float(x) for x in dpi]
                    dims = [px * 25.4 / float(res) for px, res in zip(im.size, dpi)]
                    if a.dpi and min(dpi) < a.dpi - 0.1:
                        errors.append('low raster dpi')
                else:
                    review.append('missing physical resolution')
                for px, mm in zip(im.size, (a.width_mm, a.height_mm)):
                    if mm and a.dpi and px + 1 < mm * a.dpi / 25.4:
                        errors.append('insufficient pixels at intended size')
        else:
            raise ValueError('unsupported format')
        row['mm'] = [round(n, 4) if n is not None else None for n in dims]
        for axis, val, target in zip(('width', 'height'), dims, (a.width_mm, a.height_mm)):
            if val is None:
                review.append('unknown physical ' + axis)
            elif val <= 0 or (target and abs(val - target) > a.tol_mm):
                errors.append('unexpected ' + axis)
    except Exception as exc:
        errors.append(f'{type(exc).__name__}: {exc}')
    return row


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files', type=Path, nargs='+')
    for k in ('width-mm', 'height-mm', 'dpi', 'min-pt'):
        p.add_argument('--' + k, type=positive)
    p.add_argument('--tol-mm', type=positive, default=0.1)
    p.add_argument('--font-pattern', help='allowed PDF font names, case-insensitive regex')
    p.add_argument('--strict', action='store_true', help='also exit nonzero for review items')
    args = p.parse_args()
    rows = [inspect(f, args) for f in args.files]
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return int(any(r['errors'] or (args.strict and r['review']) for r in rows))


if __name__ == '__main__':
    raise SystemExit(main())
