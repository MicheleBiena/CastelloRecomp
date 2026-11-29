#!/usr/bin/env python3
"""Audit absolute Windows audio paths in local Lingo dumps without exporting scripts."""
import argparse
import hashlib
import json
import re
from pathlib import Path, PureWindowsPath

PATH_LITERAL = re.compile(r'(?i)[a-z]:\\[^"\r\n]+\.(?:aif|aiff|aifc|wav)')


def audit(scripts, source):
    candidates = {}
    for path in source.rglob('*'):
        if path.is_file():
            candidates.setdefault(path.name.casefold(), []).append(path)
    references = {}
    for path in sorted(scripts.rglob('*.ls')):
        text = path.read_text(encoding='utf-8', errors='replace')
        for line_no, line in enumerate(text.splitlines(), 1):
            for match in PATH_LITERAL.finditer(line):
                legacy = match.group(0)
                key = legacy.casefold()
                row = references.setdefault(key, {'legacy_path': legacy, 'occurrences': []})
                row['occurrences'].append({'script': path.relative_to(scripts).as_posix(), 'line': line_no})
    for row in references.values():
        old = PureWindowsPath(row['legacy_path'])
        matches = []
        for path in sorted(candidates.get(old.name.casefold(), [])):
            relative = path.relative_to(source)
            # Prefer matching both the final directory and filename. Do not infer language.
            if path.parent.name.casefold() != old.parent.name.casefold():
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            matches.append({'path': relative.as_posix(), 'bytes': path.stat().st_size, 'sha256': digest})
        row['source_candidates'] = matches
        row['all_candidates_identical'] = len(matches) > 1 and len({m['sha256'] for m in matches}) == 1
    return {'script_files': sum(1 for _ in scripts.rglob('*.ls')),
            'absolute_audio_paths': [references[k] for k in sorted(references)]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scripts', type=Path, required=True)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    scripts, source, output = args.scripts.resolve(), args.source.resolve(), args.output.resolve()
    if not scripts.is_dir() or not source.is_dir():
        p.error('scripts and source must be directories')
    if output in (source, scripts) or source in output.parents or scripts in output.parents:
        p.error('output must be outside both input trees')
    result = audit(scripts, source)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Scripts: {result['script_files']}; distinct paths: {len(result['absolute_audio_paths'])}; report: {output}")


if __name__ == '__main__':
    main()
