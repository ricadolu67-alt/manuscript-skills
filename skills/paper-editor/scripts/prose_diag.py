"""Tier C source-level diagnostics for a LaTeX manuscript.

Usage:
  python -I prose_diag.py MAIN.tex [--fallback DIR] [--supp SUPP.tex] [--json]
  python -I prose_diag.py MAIN.tex --check-sources [--fallback DIR] [--supp SUPP.tex]
                         [--require-main TEXT ...] [--require-supp TEXT ...]

MAIN.tex is read recursively with its \\input/\\include files. Any missing
\\input/\\include target is recorded and reported explicitly rather than silently
ignored. With --fallback DIR, a file missing next to MAIN.tex is looked up in DIR.
With --supp SUPP.tex, hard-coded references to the main paper's figures or tables
are checked against MAIN.tex so stale numbering stands out.

With --check-sources (or --require-main / --require-supp), runs a static source
coverage check only, reporting loaded, missing, dynamic/ambiguous inputs and
whitespace-normalized literal text matches as JSON (exits 1 if review is needed).

All outputs are heuristic prompts for editorial judgement, not verdicts or
scientific checks. Counts are per 1,000 words of running text; displayed and
inline math count as one word.
"""

import argparse
import json
import pathlib
import re
import sys

BS = chr(92)
FORMAL = (
    'theorem', 'lemma', 'proposition', 'corollary', 'definition',
    'assumption', 'hypothesis', 'claim', 'conjecture', 'proof',
)
DISPLAY = (
    'equation', 'align', 'gather', 'multline', 'eqnarray',
    'displaymath', 'split', 'cases',
)
SKIP = ('table', 'tabular', 'thebibliography', 'tikzpicture', 'algorithm')

NARRATIVE = {
    'semicolon': r';',
    'we/our/us': r'\b(we|our|us)\b',
    '", not X"': r',\s+not\s+(?!only\b|least\b|all\b|necessarily\b)',
    'rather than': r'\brather than\b',
    'exactly/precisely': r'\b(exactly|precisely)\b',
    'turn words': r'\b(however|but|although|whereas|yet)\b',
}
REF = {
    'semicolon': ('<=3', 'reread semicolon chains in running prose'),
    'we/our/us': ('--', 'author choice: keep one voice per section'),
    '", not X"': ('<=1', 'check for defensive negations above 1'),
    'rather than': ('<=0.5', 'check for defensive contrasts'),
    'exactly/precisely': ('<=0.5', 'keep only when exactness is the point'),
    'turn words': ('--', 'check narrative stakes, not a target count'),
}
IMPERSONAL = (
    r'\b(it is (shown|seen|found|noted|clear|evident|useful|natural|easy|possible)'
    r'|this (paper|study|work) (shows|constructs|proves|reports)'
    r'|one (obtains|finds|has|gets))\b'
)
DANGLING = (
    r'(?:^|(?<=[.!?]\s))((?:[A-Z][a-z]+ing)\b[^.,;]{0,80}),\s+'
    r'(?:the|this|these|it|its|there)\b'
)
GREEK = (
    r'\\(?:alpha|beta|gamma|delta|epsilon|varepsilon|zeta|eta|theta|kappa|lambda|'
    r'mu|nu|xi|rho|sigma|tau|phi|varphi|chi|psi|omega|Gamma|Delta|Theta|Lambda|'
    r'Xi|Pi|Sigma|Phi|Psi|Omega)'
)
SYM = r'(?:[A-Za-z]|' + GREEK + r'|\\mathcal\{[A-Z]\})'
DEFINERS = [
    r'[Ll]et \$(' + SYM + r')\$ (?:be|denote) ((?:\S+ ){1,5})',
    r'(?:[Ww]rite|[Dd]enote(?: by)?|[Dd]efine|[Pp]ut|[Ss]et) \$(' + SYM + r')\$ (?:for |as |to be )?((?:\S+ ){1,5})',
    r'\$(' + SYM + r')\$ (?:denotes|is defined as|stands for) ((?:\S+ ){1,5})',
    r'with \$(' + SYM + r')\$ (?:a|an) ((?:\S+ ){1,4})',
    r'(?:the|a|an) ((?:[a-z][a-z-]+ ){1,4})\$(' + SYM + r')\$(?=[ ,.)])',
]
TICS = {
    'admissible': r'\badmissible\b',
    'retain(s/ed)': r'\bretain(s|ed|ing)?\b',
    'existential(ly)': r'\bexistential(ly)?\b',
    'explicit(ly)': r'\bexplicit(ly)?\b',
    '(un)saturat-': r'\b(un)?saturat\w*',
    'baseline': r'\bbaseline\b',
    'onset': r'\bonset\b',
    'stated range/conditions': r'\bstated\s+(comparison\s+)?(range|regime|conditions?|theorem)',
    'does not imply/claim': r'\bdoes not (assert|claim|imply|establish)\b',
    'Note that / We note': r'\b(note that|we note)\b',
}
DECL = {
    'Funding': r'funding',
    'Declaration of interests / competing interests': r'(declaration of interests?|competing interests?|conflicts? of interest)',
    'Data availability': r'data (availability|access)',
    'Author contributions / ORCID': r'(author contributions?|orcid)',
    'Acknowledgements': r'acknowledg',
    'AI-use statement': r'(artificial intelligence|\bAI\b|large language model)',
}
NUMREF = re.compile(
    r'\b(figure|fig\.|table|equation|eq\.|section|theorem|lemma|proposition|appendix)s?~?\s*\(?(S?\d+)',
    re.I,
)
CAPTION_RE = re.compile(re.escape(BS) + r'caption(?:\[[^\]]*\])?\s*\{')


def strip_tex_comments(text):
    r"""Keep \\ and \% tokens intact. An unescaped % comments out the rest of the line."""
    return re.sub(r'(\\[\\%])|%[^\n]*', r'\1', text)


def read_tree(path, fallback=None, seen=None, missing=None):
    seen = seen if seen is not None else set()
    missing = missing if missing is not None else []
    target = pathlib.Path(path)
    if not target.exists() and fallback is not None:
        candidate = pathlib.Path(fallback) / target.name
        if candidate.exists():
            target = candidate
    if not target.exists():
        missing.append(str(path))
        return ''
    resolved = target.resolve()
    if resolved in seen:
        return ''
    seen.add(resolved)
    text = target.read_text(encoding='utf-8', errors='replace')
    text = strip_tex_comments(text)

    def sub(m):
        name = m.group(2).strip()
        if not name.endswith('.tex'):
            name += '.tex'
        return read_tree(target.parent / name, fallback, seen, missing)

    return re.sub(re.escape(BS) + r'(input|include)\{([^}]*)\}', sub, text)


def trace_source(source, fallback=None, expected=()):
    """Report statically visible TeX inputs and literal phrases. Never run TeX."""
    start = pathlib.Path(source).resolve()
    roots = [start.parent]
    if fallback:
        roots.append(pathlib.Path(fallback).resolve())
    loaded, missing, uncertain, hits = [], [], [], []
    active = set()
    visited = set()
    static = re.compile(r'\\(?:input|include)(?![A-Za-z@])\s*(?:\{([^{}]*)\}|([^\s{}%]+))?')

    def walk(path):
        if path in active:
            uncertain.append('cycle: ' + str(path))
            return ''
        if path in visited:
            uncertain.append('repeated input: ' + str(path))
            return ''
        visited.add(path)
        if not path.is_file():
            missing.append(str(path))
            return ''
        active.add(path)
        loaded.append(str(path))
        body = path.read_text(encoding='utf-8-sig')
        body = strip_tex_comments(body)

        def sub(match):
            name = (match[1] or match[2] or '').strip()
            if not name or any(c in name for c in '\\#$~{}:') or pathlib.Path(name).is_absolute():
                uncertain.append('dynamic or absolute input in ' + str(path) + ': ' + name)
                return ' '
            rel = pathlib.Path(name)
            if not rel.suffix:
                rel = rel.with_suffix('.tex')
            if rel.suffix.lower() != '.tex':
                uncertain.append('non-TeX input in ' + str(path) + ': ' + name)
                return ' '
            choices = []
            for folder in (roots[0], path.parent, *roots[1:]):
                child = (folder / rel).resolve()
                if any(child.is_relative_to(d) for d in roots) and child.is_file() and child not in choices:
                    choices.append(child)
            if not choices:
                missing.append(str(path) + ' -> ' + name)
                return ' '
            if len(choices) > 1:
                uncertain.append('ambiguous input: ' + str(choices))
                return ' '
            return '\n' + walk(choices[0]) + '\n'

        body = static.sub(sub, body)
        active.remove(path)
        return body

    raw = walk(start)
    text = ' '.join(raw.split())
    for phrase in expected:
        literal = ' '.join(phrase.split())
        if not literal:
            raise ValueError('empty expected text')
        hits.append({'text': phrase, 'count': text.count(literal)})
    return {
        'files': loaded,
        'missing': missing,
        'unresolved': uncertain,
        'matches': hits,
        'needs_review': bool(missing or uncertain or any(h['count'] == 0 for h in hits)),
    }


def braced(text, idx):
    """Return the end index of the brace group starting at text[idx] == '{'."""
    depth = 0
    for j in range(idx, len(text)):
        depth += {'{': 1, '}': -1}.get(text[j], 0)
        if depth == 0:
            return j + 1
    return len(text)


def strip_env(text, names, repl=' '):
    for name in names:
        text = re.sub(
            re.escape(BS) + r'begin\{' + name + r'\*?\}.*?' + re.escape(BS) + r'end\{' + name + r'\*?\}',
            repl,
            text,
            flags=re.S,
        )
    return text


def words_of(text):
    text = re.sub(
        r'\$\$.*?\$\$|\$[^$]*\$|' + re.escape(BS) + r'\[.*?' + re.escape(BS) + r'\]',
        ' X ',
        text,
        flags=re.S,
    )
    text = re.sub(re.escape(BS) + r'(ref|eqref|cref|Cref|label|cite\w*)\{[^}]*\}', ' R ', text)
    text = re.sub(re.escape(BS) + r'[a-zA-Z@]+\*?', ' ', text)
    text = re.sub(r'[{}~]', ' ', text)
    return text


def rate(pat, text, word_count):
    return 1000.0 * len(re.findall(pat, text, flags=re.I)) / max(word_count, 1)


def extract_captions(text):
    out = []
    pat = re.escape(BS) + r'begin\{(figure|table)\*?\}(.*?)' + re.escape(BS) + r'end\{\1\*?\}'
    for m in re.finditer(pat, text, flags=re.S):
        body = m.group(2)
        cm = CAPTION_RE.search(body)
        if cm:
            brace_start = cm.end() - 1
            cap = body[brace_start + 1:braced(body, brace_start) - 1]
        else:
            cap = ''
        lab = re.search(re.escape(BS) + r'label\{([^}]*)\}', body)
        out.append((m.group(1), lab.group(1) if lab else '?', cap, m.start()))
    return out


def analyze(main_path, fallback=None, supp_path=None):
    """Run all diagnostics and return a structured report dictionary."""
    missing_inputs = []
    raw = read_tree(main_path, fallback, missing=missing_inputs)
    formal_names = tuple(sorted(set(FORMAL) | set(re.findall(
        re.escape(BS) + r'(?:newtheorem\*?|declaretheorem(?:\[[^\]]*\])?)\{([^}]*)\}',
        raw,
    ))))
    body = raw.split(BS + 'begin{document}')[-1].split(BS + 'end{document}')[0]
    main_part = body.split(BS + 'appendix')[0]
    app_part = body[len(main_part):]

    def split_part(part):
        fo = strip_env(strip_env(part, ('figure', 'table') + SKIP), DISPLAY)
        env = '|'.join(re.escape(n) for n in formal_names)
        formal = ' '.join(re.findall(
            re.escape(BS) + r'begin\{(?:' + env + r')\*?\}(.*?)' + re.escape(BS) + r'end\{(?:' + env + r')\*?\}',
            fo,
            flags=re.S,
        ))
        nar = words_of(strip_env(fo, formal_names))
        return nar, words_of(formal)

    nw, fw1 = split_part(main_part)
    aw, fw2 = split_part(app_part)
    fw = fw1 + ' ' + fw2
    word_count = lambda w: len(re.findall(r'[A-Za-z]+', w))
    nn, an, fn = word_count(nw), word_count(aw), word_count(fw)

    narrative_rates = {
        k: {
            'main': round(rate(p, nw, nn), 2),
            'appendix': round(rate(p, aw, an), 2),
            'formal': round(rate(p, fw, fn), 2),
            'default': REF[k][0],
            'reference': REF[k][1],
        }
        for k, p in NARRATIVE.items()
    }
    tic_hits = {
        k: round(rate(p, nw, nn), 2)
        for k, p in TICS.items()
        if re.search(p, nw, re.I)
    }

    semicolons_by_section = []
    for sec in re.split(re.escape(BS) + r'section\*?\{', main_part)[1:]:
        title = re.sub(r'\s+', ' ', sec[:braced('{' + sec, 0) - 2])
        w, _ = split_part(sec)
        n = word_count(w)
        if n >= 100:
            semicolons_by_section.append({
                'section': title,
                'words': n,
                'semicolon_per_1k': round(rate(';', w, n), 2),
            })

    voice_by_section = []
    for sec in re.split(re.escape(BS) + r'section\*?\{', body)[1:]:
        title = re.sub(r'\s+', ' ', sec[:braced('{' + sec, 0) - 2])
        w = words_of(strip_env(strip_env(sec, ('figure', 'table') + SKIP), DISPLAY))
        we = len(re.findall(NARRATIVE['we/our/us'], w, re.I))
        imp = len(re.findall(IMPERSONAL, w, re.I))
        if we or imp:
            voice_by_section.append({
                'section': title,
                'we': we,
                'impersonal': imp,
                'mixed': bool(we and imp),
            })

    no_heads = re.sub(
        re.escape(BS) + r'(?:sub)*section\*?\{[^}]*\}|' + re.escape(BS) + r'paragraph\{[^}]*\}',
        '. ',
        body,
    )
    flat = re.sub(r'\s+', ' ', words_of(strip_env(strip_env(no_heads, ('figure', 'table') + SKIP), DISPLAY)))
    dangling = [m.group(0) for m in re.finditer(DANGLING, flat)]

    def make_locator(text):
        starts = [
            (m.start(), re.sub(r'\s+', ' ', text[m.end():m.end() + 40].split('}')[0]))
            for m in re.finditer(re.escape(BS) + r'(?:sub)?section\*?\{', text)
        ]

        def where(pos):
            name = 'front matter'
            for start, title in starts:
                if start <= pos:
                    name = title
            return name

        return where

    preps = {'of', 'from', 'at', 'near', 'along', 'by', 'to', 'in', 'for', 'with', 'between', 'on', 'and', 'or'}
    defs = {}
    prose_body = strip_env(body, ('figure', 'table') + SKIP)
    where = make_locator(prose_body)
    for pat in DEFINERS:
        for m in re.finditer(pat, prose_body):
            groups = m.groups()
            sym, desc = (groups[1], groups[0]) if pat.startswith('(?:the') else (groups[0], groups[1])
            desc = re.sub(r'\$[^$]*\$', 'X', desc).strip().rstrip(',.;')
            if not desc or (pat.startswith('(?:the') and desc.split()[-1] in preps):
                continue
            defs.setdefault(sym, []).append((where(m.start()), desc))

    where_all = make_locator(body)
    disp_re = re.escape(BS) + r'begin\{(?:equation|align)\*?\}(.*?)' + re.escape(BS) + r'end\{(?:equation|align)\*?\}'
    for m in re.finditer(disp_re, body, flags=re.S):
        for d in re.finditer(
            r'(?:^|\\\\|,\\qquad|\\qquad)\s*(?:\\label\{[^}]*\}\s*)?(' + SYM + r')\s*=(?!=)',
            m.group(1),
        ):
            defs.setdefault(d.group(1), []).append(
                (where_all(m.start()), '(display) ' + m.group(1)[d.end():d.end() + 30].strip())
            )

    redefined_symbols = {}
    for sym, items in sorted(defs.items()):
        places = {p for p, _ in items}
        descs = {d.split(' ')[0] + ' ' + ' '.join(d.split(' ')[1:3]) for _, d in items}
        if len(places) >= 2 and len(descs) >= 2:
            redefined_symbols[sym] = [{'location': p, 'description': d} for p, d in items[:5]]

    caps = extract_captions(body)
    caption_stats = []
    for kind, lab, cap, _ in caps:
        wc = len(re.findall(r'[A-Za-z]+', words_of(cap)))
        caption_stats.append({'kind': kind, 'label': lab, 'words': wc, 'long': wc > 120})

    pos_words = lambda i: len(re.findall(r'[A-Za-z]+', words_of(strip_env(body[:i], ('figure', 'table') + DISPLAY))))
    float_placement = []
    body_no_floats = strip_env(body, ('figure', 'table'))
    for kind, lab, cap, start in caps:
        if lab == '?':
            continue
        ref_m = re.search(re.escape(BS) + r'(ref|cref|Cref|autoref)\{' + re.escape(lab) + r'\}', body_no_floats)
        if not ref_m:
            float_placement.append({'label': lab, 'gap_words': None, 'unreferenced': True, 'far': False})
            continue
        first = len(re.findall(r'[A-Za-z]+', words_of(strip_env(body_no_floats[:ref_m.start()], DISPLAY))))
        gap = pos_words(start) - first
        float_placement.append({
            'label': lab,
            'gap_words': gap,
            'unreferenced': False,
            'far': gap > 1500 or gap < -400,
        })

    cmd = re.escape(BS) + r'(?:section\*?|bmhead|paragraph\*?|subsection\*?|backsection)(?:\[([^\]]*)\])?\{([^}]*)\}'
    heads = ' '.join(' '.join(g) for g in re.findall(cmd, body))
    heads += ' ' + ' '.join(re.findall(re.escape(BS) + r'begin\{(?:bmhead|backsection)\}\[([^\]]*)\]', body))
    heads += ' ' + main_part[-6000:]
    declarations = {k: bool(re.search(p, heads, re.I)) for k, p in DECL.items()}

    cleaned = re.sub(re.escape(BS) + r'cite\w*\*?(\[[^\]]*\])*\{[^}]*\}', ' CITEDWORK ', strip_env(main_part, DISPLAY))
    cleaned = words_of(cleaned)
    hardcoded_refs = []
    for m in NUMREF.finditer(cleaned):
        window = cleaned[max(0, m.start() - 60):m.end() + 60]
        if not re.search(r'CITEDWORK|\btheir\b', window):
            hardcoded_refs.append(re.sub(r'\s+', ' ', cleaned[max(0, m.start() - 40):m.end() + 20]).strip())

    supp_refs = []
    supp_missing = []
    if supp_path:
        figs = [(lab, cap) for kind, lab, cap, _ in caps if kind == 'figure']
        tabs = [(lab, cap) for kind, lab, cap, _ in caps if kind == 'table']
        supp_text = read_tree(supp_path, fallback, missing=supp_missing)
        supp_pat = re.compile(
            r'(figure|fig\.|table|section|equation|eq\.|theorem)s?~?\s*(\d+)(?:\(\\textit\{\w\}\)|\(\w\))?([^.]{0,60})',
            re.I,
        )
        for m in supp_pat.finditer(supp_text):
            ctx = supp_text[max(0, m.start() - 60):m.end() + 40].replace('\n', ' ')
            if 'main' not in ctx.lower():
                continue
            kind = m.group(1).lower()
            num = int(m.group(2))
            entry = {'snippet': m.group(0)[:60].strip(), 'kind': kind, 'number': num, 'out_of_range': False}
            if kind in {'figure', 'fig.'}:
                if 1 <= num <= len(figs):
                    lab, cap = figs[num - 1]
                    entry['mapped_label'] = lab
                    entry['mapped_caption'] = re.sub(r'\s+', ' ', cap)[:80]
                else:
                    entry['out_of_range'] = True
                    entry['note'] = f'main has only {len(figs)} figures'
            elif kind == 'table':
                if 1 <= num <= len(tabs):
                    lab, cap = tabs[num - 1]
                    entry['mapped_label'] = lab
                    entry['mapped_caption'] = re.sub(r'\s+', ' ', cap)[:80]
                else:
                    entry['out_of_range'] = True
                    entry['note'] = f'main has only {len(tabs)} tables'
            supp_refs.append(entry)

    return {
        'main_path': str(main_path),
        'supp_path': str(supp_path) if supp_path else None,
        'missing_inputs': missing_inputs + supp_missing,
        'word_counts': {'main': nn, 'appendix': an, 'formal': fn},
        'narrative_rates': narrative_rates,
        'tic_hits': tic_hits,
        'semicolons_by_section': semicolons_by_section,
        'voice_by_section': voice_by_section,
        'dangling_participles': dangling,
        'redefined_symbols': redefined_symbols,
        'captions': caption_stats,
        'float_placement': float_placement,
        'declarations': declarations,
        'hardcoded_refs': hardcoded_refs[:20],
        'supplement_refs': supp_refs,
    }


def print_report(rep):
    wc = rep['word_counts']
    print(f'== {rep["main_path"]}')
    print(f'main running text {wc["main"]} words; appendix running text {wc["appendix"]}; theorem/proof environments {wc["formal"]}')
    if rep['missing_inputs']:
        print('\n[WARNING] Missing \\input/\\include files (coverage incomplete):')
        for item in rep['missing_inputs']:
            print(f'  - {item}')

    print('\n[Punctuation, Voice & Contrast] (per 1k words; heuristics only)')
    print(f'{"":20s}{"main":>8s}{"appendix":>9s}{"formal":>8s}  default  note')
    for k, row in rep['narrative_rates'].items():
        print(f'{k:20s}{row["main"]:8.1f}{row["appendix"]:9.1f}{row["formal"]:8.1f}  {row["default"]:7s}  {row["reference"]}')
    if rep['tic_hits']:
        print('  tic hits (main): ' + ', '.join(f'{k} {v:.1f}' for k, v in rep['tic_hits'].items()))
    else:
        print('  tic hits (main): none')
    print('  semicolons by section (main running text):')
    for s in rep['semicolons_by_section']:
        print(f'    {s["section"][:44]:46s}{s["words"]:6d} words {s["semicolon_per_1k"]:6.1f}')

    print('\n[Voice Consistency & Participles] (inspect sections marked <-- both)')
    for s in rep['voice_by_section']:
        flag = '  <-- both' if s['mixed'] else ''
        print(f'    {s["section"][:44]:46s} we {s["we"]:3d}  impersonal {s["impersonal"]:3d}{flag}')
    dang = rep['dangling_participles']
    print('  possible dangling participles: ' + (str(len(dang)) if dang else 'none'))
    for d in dang[:8]:
        print('    "' + d[:100] + '"')

    print('\n[Notation Reuse] (symbols with multiple defining phrases across sections)')
    if rep['redefined_symbols']:
        for sym, items in rep['redefined_symbols'].items():
            print(f'  ${sym}$:')
            for it in items:
                print(f'    {it["location"][:34]:36s} {it["description"][:60]}')
    else:
        print('  none')

    print('\n[Captions] (word count; reread long captions above 120 words)')
    for c in rep['captions']:
        flag = '  <-- long' if c['long'] else ''
        print(f'  {c["kind"]:6s} {c["label"]:24s} {c["words"]:4d}{flag}')

    print('\n[Float Placement] (running-text words between first citation and float)')
    for fp in rep['float_placement']:
        if fp['unreferenced']:
            print(f'  {fp["label"]:24s} never referenced  <--')
        else:
            flag = '  <-- far' if fp['far'] else ''
            print(f'  {fp["label"]:24s} {fp["gap_words"]:+6d}{flag}')

    print('\n[Declarations & End Matter] (presence only; verify against venue author guide)')
    for k, present in rep['declarations'].items():
        print(f'  {k:46s} {"present" if present else "absent"}')

    print('\n[Hard-Coded Numbers] (candidates that should use \\ref in main text)')
    if rep['hardcoded_refs']:
        for hit in rep['hardcoded_refs']:
            print('  ' + hit)
    else:
        print('  none')

    if rep['supp_path']:
        print(f'\n[Supplement Cross-References] ({rep["supp_path"]})')
        if rep['supplement_refs']:
            for sr in rep['supplement_refs']:
                line = f'  "{sr["snippet"]}"'
                if sr.get('out_of_range'):
                    line += f'  -> {sr["note"]}  <--'
                elif 'mapped_label' in sr:
                    line += f'  -> main {sr["kind"]} {sr["number"]} is {sr["mapped_label"]}: "{sr["mapped_caption"]}..."'
                print(line)
        else:
            print('  none')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Tier C LaTeX source diagnostics (heuristics, not verdicts).')
    ap.add_argument('main', help='Path to main LaTeX file')
    ap.add_argument('--fallback', help='Fallback directory for missing \\input files')
    ap.add_argument('--supp', help='Optional supplement LaTeX file')
    ap.add_argument('--json', action='store_true', help='Print structured JSON report')
    ap.add_argument('--check-sources', action='store_true', help='Static source coverage only, JSON')
    ap.add_argument('--require-main', action='append', default=[], help='Literal text expected in main source')
    ap.add_argument('--require-supp', action='append', default=[], help='Literal text expected in supplementary source')
    args = ap.parse_args()

    if args.require_supp and not args.supp:
        ap.error('--require-supp needs --supp')
    if args.check_sources or args.require_main or args.require_supp:
        try:
            report = {'main': trace_source(args.main, args.fallback, args.require_main)}
            if args.supp:
                report['supplement'] = trace_source(args.supp, None, args.require_supp)
        except (OSError, ValueError) as exc:
            ap.error(str(exc))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(any(s['needs_review'] for s in report.values()))

    rep = analyze(args.main, fallback=args.fallback, supp_path=args.supp)
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print_report(rep)
    return 0


if __name__ == '__main__':
    sys.exit(main())
