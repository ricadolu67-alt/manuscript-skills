"""Journal figure profile router shared by physstyle and preflight checks."""

import argparse
import json
import re

WIDTHS_MM = {
    'jfm.text': 134.96,          # JFM-FLM_Au.cls: \textwidth = 32pc = 384 pt
    'prl.col': 86.0,             # APS style guide 8.6 cm
    'prl.page': 178.0,           # APS style guide 17.8 cm
    'elsevier.single': 90.0,     # Elsevier artwork guide
    'elsevier.onehalf': 140.0,
    'elsevier.full': 190.0,
    'nature.col': 89.0,          # Nature single column
    'nature.full': 183.0,        # Nature full width
}

GROUPS = {
    'jfm': ('jfm', 'journal of fluid mechanics', 'j fluid mech'),
    'pof': ('pof', 'physics of fluids', 'phys fluids'),
    'prl': (
        'aps', 'prl', 'pre', 'prf',
        'physical review letters', 'physical review e', 'physical review fluids',
        'phys rev lett', 'phys rev e', 'phys rev fluids',
    ),
    'elsevier': (
        'elsevier', 'jsv', 'jnnfm', 'ijmf',
        'journal of sound and vibration',
        'journal of non-newtonian fluid mechanics',
        'international journal of multiphase flow',
    ),
    'math': (
        'math', 'arma', 'archive for rational mechanics and analysis',
        'arch ration mech anal', 'nonlinearity', 'siam',
    ),
    'engineering': ('engineering', 'spe', 'spej', 'spe journal', 'wrr', 'water resources research'),
    'nature': ('nature', 'science', 'cell', 'nature communications', 'nature machine intelligence'),
    'physics': ('physics', 'physstyle'),
}


def key(name):
    return re.sub(r'[^a-z0-9]', '', name.lower())


ALIASES = {key(alias): group for group, aliases in GROUPS.items() for alias in aliases}
STYLES = ('auto', 'physstyle', *GROUPS)


def resolve(journal='', style='auto'):
    group = ALIASES.get(key(journal))
    if style not in STYLES:
        raise ValueError(f'Unknown figure style {style}')
    if style == 'nature' or (style == 'auto' and group == 'nature'):
        return {
            'style': 'nature',
            'preset': 'nature',
            'font': 'sans',
            'widths_mm': [WIDTHS_MM['nature.col'], WIDTHS_MM['nature.full']],
        }
    target = (group or 'physics') if style in ('physstyle', 'auto') else style
    widths = [mm for name, mm in WIDTHS_MM.items() if name.startswith(target + '.')]
    return {
        'style': 'physstyle',
        'preset': target,
        'font': 'sans' if target in ('engineering', 'nature') else 'serif',
        'widths_mm': widths,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('journal', nargs='?', default='')
    parser.add_argument('--style', choices=STYLES, default='auto')
    args = parser.parse_args()
    print(json.dumps(resolve(args.journal, args.style)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
