#!/usr/bin/env python3
"""Inventory explicit movie links in local ProjectorRays script dumps.

This static survey is incomplete: dynamic names, indirect calls, runtime conditions,
and links not represented by decompiled source require separate investigation.
"""
import argparse
import collections
import json
import re
from pathlib import Path, PureWindowsPath

GO_OR_PLAY = re.compile(r'^\s*(?:go|play)\s*\((.*)\)', re.I)
QUOTED_MOVIE = re.compile(r'^"([^"\r\n]+\.(?:dir|dxr|cst|cxt|dcr|exe))"$', re.I)


def split_arguments(text):
    """Split top-level call arguments; return None for unbalanced syntax."""
    parts, start, depth, quoted = [], 0, 0, False
    i = 0
    while i < len(text):
        char = text[i]
        if char == '"':
            if quoted and i + 1 < len(text) and text[i + 1] == '"':
                i += 2
                continue
            quoted = not quoted
        elif not quoted:
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1
                if depth < 0:
                    return None
            elif char == ',' and depth == 0:
                parts.append(text[start:i].strip())
                start = i + 1
        i += 1
    if quoted or depth:
        return None
    parts.append(text[start:].strip())
    return parts


def collect(scripts, source):
    actual = {}
    for path in source.rglob('*'):
        if path.is_file() and path.suffix.casefold() in ('.dir', '.dxr', '.cst', '.cxt', '.dcr', '.exe'):
            actual.setdefault(path.name.casefold(), []).append(path.relative_to(source).as_posix())
    links = collections.Counter()
    for path in scripts.rglob('*.ls'):
        relative = path.relative_to(scripts)
        if len(relative.parts) < 2:
            continue
        # ProjectorRays output is grouped by source movie at the first level.
        origin = relative.parts[0]
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            call = GO_OR_PLAY.search(line)
            if not call:
                continue
            # In Director, one-argument go/play names a frame, not a movie.
            # Count only a literal second argument; skip concatenated/dynamic names.
            arguments = split_arguments(call.group(1))
            if arguments is None or len(arguments) != 2:
                continue
            movie = QUOTED_MOVIE.fullmatch(arguments[1])
            if not movie:
                continue
            name = movie.group(1)
            basename = PureWindowsPath(name.replace('/', '\\')).name.casefold()
            candidates = actual.get(basename, [])
            # More than one physical candidate is ambiguous and stays explicit.
            targets = tuple(sorted(candidates))
            links[(origin, basename, targets)] += 1
    edges = [{'origin_movie': source_name, 'target_basename': target,
              'source_candidates': list(candidates), 'occurrences': count,
              'resolution': 'matched' if len(candidates) == 1 else ('ambiguous' if candidates else 'unmatched')}
             for (source_name, target, candidates), count in sorted(links.items())]
    return {'method': 'literal second arguments in decompiled two-argument go/play calls; incomplete static graph',
            'script_files': sum(1 for _ in scripts.rglob('*.ls')),
            'source_director_files': sum(len(v) for v in actual.values()), 'edges': edges}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scripts', type=Path, required=True)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    scripts, source, output = args.scripts.resolve(), args.source.resolve(), args.output.resolve()
    if not scripts.is_dir() or not source.is_dir():
        p.error('scripts and source must be directories')
    if source in output.parents or scripts in output.parents or output in (source, scripts):
        p.error('output must be outside input trees')
    result = collect(scripts, source)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    counts = collections.Counter(x['resolution'] for x in result['edges'])
    print('scripts:', result['script_files'], 'edges:', len(result['edges']), 'resolution:', dict(counts))


if __name__ == '__main__':
    main()
