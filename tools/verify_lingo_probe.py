#!/usr/bin/env python3
"""Verify that an experimental game copy contains exactly the planned Lingo changes."""
import argparse
import hashlib
from pathlib import Path

from prepare_lingo_probe import FILES, plan_movie


def file_digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def files_by_path(root):
    result = {}
    for p in root.rglob('*'):
        if p.is_symlink():
            raise ValueError('symbolic links are not supported: ' + str(p))
        if p.is_file():
            key = p.relative_to(root).as_posix().casefold()
            if key in result:
                raise ValueError('case-insensitive duplicate path: ' + key)
            result[key] = p
    return result


def verify(source, candidate):
    originals, copies = files_by_path(source), files_by_path(candidate)
    missing = sorted(originals.keys() - copies.keys())
    extra = sorted(copies.keys() - originals.keys())
    incorrect = []
    planned = {'castello/' + name.casefold(): spec for name, spec in FILES.items()}
    for key in sorted(originals.keys() & copies.keys()):
        if key in planned:
            expected, _ = plan_movie(originals[key].read_bytes(), planned[key])
            matches = copies[key].read_bytes() == expected
        else:
            matches = originals[key].stat().st_size == copies[key].stat().st_size and file_digest(originals[key]) == file_digest(copies[key])
        if not matches:
            incorrect.append(key)
    for key in planned.keys() - originals.keys():
        if key not in missing:
            missing.append(key)
    return {'original_files': len(originals), 'candidate_files': len(copies),
            'missing': sorted(missing), 'extra': extra, 'incorrect': incorrect}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    a = parser.parse_args()
    source, candidate = a.source.resolve(), a.candidate.resolve()
    if not source.is_dir() or not candidate.is_dir() or source == candidate:
        parser.error('source and candidate must be different existing directories')
    r = verify(source, candidate)
    print('source files:', r['original_files'], 'candidate files:', r['candidate_files'])
    for name in ('missing', 'extra', 'incorrect'):
        print(name + ':', len(r[name]))
        for path in r[name]:
            print(' ', path)
    if r['missing'] or r['extra'] or r['incorrect']:
        raise SystemExit(1)
    print('All files match the original or the exact planned changes.')


if __name__ == '__main__':
    main()
