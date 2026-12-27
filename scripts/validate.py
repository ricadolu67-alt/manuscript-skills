"""Check the portable project's structure and integrity without running a model."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

SKILLS = (
    'science-ledger', 'paper-author', 'paper-figure', 'paper-editor',
    'paper-literature', 'paper-verifier', 'paper-reviewer',
)
IGNORED = {'.git', '__pycache__', '.venv', '.pytest_cache'}
LOCAL_DENY_FILE = '.deny-patterns.local'
IGNORED_LOCAL_FILES = {'EXEMPLARS.local.md', LOCAL_DENY_FILE}
IGNORED_LOCAL_DIRS = (
    ('skills', 'paper-author', 'exemplars', 'local'),
)
MANIFEST = 'MANIFEST.sha256'


def _is_ignored(rel_parts):
    if any(part in IGNORED for part in rel_parts):
        return True
    if rel_parts and rel_parts[-1] in IGNORED_LOCAL_FILES:
        return True
    for prefix in IGNORED_LOCAL_DIRS:
        if len(rel_parts) >= len(prefix) and tuple(rel_parts[:len(prefix)]) == prefix:
            return True
    return False


def project_files(root):
    return sorted(
        (p for p in root.rglob('*')
         if p.is_file() and not _is_ignored(p.relative_to(root).parts)
         and p.suffix not in {'.pyc', '.pyo'}),
        key=lambda p: p.relative_to(root).as_posix(),
    )


def manifest_text(root):
    return ''.join(
        f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n'
        for p in project_files(root) if p.name != MANIFEST
    )


def metadata_errors(text, expected_name):
    """Validate the package's deliberately small frontmatter subset."""
    errors = []
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    if not match:
        return ['missing or malformed frontmatter delimiters']
    header = match.group(1)
    name = re.search(r'^name:\s*([a-z0-9-]+)\s*$', header, re.M)
    if not name or name.group(1) != expected_name:
        errors.append('name does not match the skill directory')
    description = re.search(r'^description:\s*(.*?)(?=\n[^ \t]|\Z)', header, re.S | re.M)
    if not description:
        errors.append('missing description')
    else:
        value = description.group(1).strip()
        if value in {'', '>', '|', '>-', '|-'} or '[TODO:' in value:
            errors.append('empty or unfinished description')
    keys = re.findall(r'^([a-zA-Z][\w-]*):', header, re.M)
    if len(keys) != len(set(keys)):
        errors.append('duplicate frontmatter fields')
    if set(keys) - {'name', 'description', 'metadata', 'license', 'allowed-tools'}:
        errors.append('unsupported frontmatter field in this package')
    return errors


def local_link_error(root, source, target):
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or target.startswith('#'):
        return None
    raw = unquote(parsed.path)
    if not raw:
        return None
    resolved = (source.parent / raw).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return f'local link escapes project: {target}'
    if not resolved.exists():
        return f'broken local link: {target}'
    return None


def validate(root, verify_manifest=True, extra_deny_patterns=()):
    root = root.resolve()
    errors = []
    deny_rules = []
    for line_no, pattern in enumerate(extra_deny_patterns, 1):
        if isinstance(pattern, str):
            pattern = pattern.strip()
            if not pattern or pattern.startswith('#'):
                continue
        try:
            deny_rules.append((line_no, re.compile(pattern)))
        except (re.error, ValueError, OverflowError, RecursionError):
            # Regex diagnostics can contain private fragments of the pattern.
            return [f'invalid local deny pattern at line {line_no}']

    for required in ('README.md', 'LICENSE', 'CONTRIBUTING.md', 'VERSION', 'docs/USAGE.md', '.gitattributes'):
        if not (root / required).is_file():
            errors.append(f'missing required project file: {required}')
    attributes = root / '.gitattributes'
    if attributes.exists() and '* text eol=lf' not in attributes.read_text(encoding='utf-8').splitlines():
        errors.append('missing explicit LF checkout rule')
    skills_dir = root / 'skills'
    entries = []
    if skills_dir.is_dir():
        entries = [p for p in skills_dir.iterdir() if not (p.name in IGNORED_LOCAL_FILES and p.is_file())]
    if {p.name for p in entries} != set(SKILLS) or any(not p.is_dir() for p in entries):
        errors.append('skills/ must contain exactly the seven skill directories')
    for skill in SKILLS:
        license_path = root / 'skills' / skill / 'LICENSE'
        if not license_path.is_file():
            errors.append(f'missing standalone skill license: {skill}')
        elif (root / 'LICENSE').is_file() and license_path.read_bytes() != (root / 'LICENSE').read_bytes():
            errors.append(f'standalone skill license differs: {skill}')
        p = root / 'skills' / skill / 'SKILL.md'
        if not p.is_file():
            errors.append(f'missing skill entrypoint: {skill}')
        else:
            try:
                errors.extend(f'{skill}: {e}' for e in metadata_errors(p.read_text(encoding='utf-8'), skill))
            except UnicodeError:
                errors.append(f'{skill}: entrypoint is not UTF-8')
    for p in project_files(root):
        rel = p.relative_to(root).as_posix()
        if p.is_symlink():
            errors.append(f'symlinks are not packaged: {rel}')
        if p.suffix.lower() in {'.pdf', '.docx', '.zip', '.txt'}:
            errors.append(f'unexpected bundled document or archive: {rel}')
        data = p.read_bytes()
        try:
            text = data.decode('utf-8')
        except UnicodeError:
            errors.append(f'not UTF-8 text: {rel}')
            continue
        if '\x00' in text or '\r' in text or text.startswith('\ufeff'):
            errors.append(f'nonportable text encoding or line endings: {rel}')
        # Secondary diagnostics can also quote source text, e.g. a broken link.
        matches = [line_no for line_no, rule in deny_rules if rule.search(text)]
        for line_no in matches:
            errors.append(f'matched local deny pattern at line {line_no}: {rel}')
        if p.suffix == '.py':
            try:
                compile(text, rel, 'exec')
            except SyntaxError as exc:
                detail = '' if matches else f': {exc.msg}'
                errors.append(f'python syntax error in {rel}{detail}')
        if p.suffix == '.md':
            if re.search(r'\b[A-Za-z]:[/\\]|/(?:Users|home)/[^/\s]+/', text):
                errors.append(f'personal absolute path: {rel}')
            if re.search(
                r'EVAL_R[0-9]|LEASE_ACTIVE|Our drafts \(range\)|claim_evidence_matrix\.csv|'
                r'nature-polishing|nature-figure|nature-academic-search|nature-citation|'
                r'nature-ref-verifier|nature-paper-card|nature-reviewer|nature-response|'
                r'nature-statistics',
                text,
            ):
                errors.append(f'private example or internal coordination marker: {rel}')
            if re.search(r'(?im)^\s*(?:generated_by|approved_by|checked_by|detected_by|co-authored-by|author)\s*:', text):
                errors.append(f'automatic attribution or approval field: {rel}')
            if re.search(r'(?i)(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN .*PRIVATE KEY-----)', text):
                errors.append(f'possible credential: {rel}')
            for target in re.findall(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)', text):
                err = local_link_error(root, p, target)
                if err:
                    if matches:
                        err = err.partition(':')[0]
                    errors.append(f'{rel}: {err}')
    shared_pairs = (
        ('references/defensive_vs_native.md', 'shared reference differs: defensive_vs_native.md'),
        ('references/native_criteria.md', 'shared reference differs: native_criteria.md'),
        ('references/ledger_fields.md', 'shared reference differs: ledger_fields.md'),
        ('scripts/prose_diag.py', 'shared script differs: prose_diag.py'),
    )
    for rel_sub, msg in shared_pairs:
        a = root / 'skills/paper-author' / rel_sub
        b = root / 'skills/paper-editor' / rel_sub
        if a.is_file() != b.is_file():
            errors.append(msg)
        elif a.is_file() and b.is_file() and a.read_bytes() != b.read_bytes():
            errors.append(msg)
    checks = root / 'skills/science-ledger/templates/checks.csv'
    if checks.exists():
        rows = list(csv.reader(io.StringIO(checks.read_text(encoding='utf-8'))))
        if not rows or any(len(row) != len(rows[0]) for row in rows[1:] if row):
            errors.append('checks.csv has inconsistent columns')
        elif 'check_status' not in rows[0]:
            errors.append('checks.csv is missing check_status')
        else:
            index = rows[0].index('check_status')
            if any(row[index] != 'NOT_CHECKED' for row in rows[1:] if row):
                errors.append('blank checks template must not predeclare successful checks')
    if verify_manifest:
        path = root / MANIFEST
        if not path.exists():
            errors.append('missing MANIFEST.sha256')
        elif path.read_text(encoding='utf-8') != manifest_text(root):
            errors.append('manifest mismatch: inspect changes before refreshing')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--write-manifest', action='store_true', help='refresh checksums after reviewing intentional changes')
    parser.add_argument('--deny-patterns', type=Path,
                        help=f'UTF-8 file with one regex per line. Inside the project use {LOCAL_DENY_FILE}.')
    args = parser.parse_args()
    extra_patterns = ()
    if args.deny_patterns:
        try:
            rules = args.deny_patterns.resolve()
            if rules.is_relative_to(args.root.resolve()) and rules.name != LOCAL_DENY_FILE:
                parser.error(f'--deny-patterns: use {LOCAL_DENY_FILE} inside the project or store the file outside it')
            extra_patterns = rules.read_text(encoding='utf-8-sig').splitlines()
        except (OSError, UnicodeError, RuntimeError):
            parser.error('--deny-patterns: expected a readable UTF-8 file')
    errors = validate(args.root, verify_manifest=not args.write_manifest, extra_deny_patterns=extra_patterns)
    if errors:
        for error in errors:
            print(f'ERROR: {error}')
        return 1
    if args.write_manifest:
        (args.root / MANIFEST).write_text(manifest_text(args.root), encoding='utf-8', newline='\n')
        print('Manifest refreshed.')
    else:
        print('PASS: project structure, references, scripts, text hygiene and manifest.')
        print('Scope: static checks only; model behavior and scientific correctness are not evaluated.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
