#!/usr/bin/env python3
"""Compute Director detection fingerprints for user-supplied files.

MD5 is used solely for compatibility with ScummVM's tail detector; SHA-256 is
reported separately for integrity. This does not prove an edition is unique.
"""
import argparse
import hashlib
import json
from pathlib import Path


def fingerprint(path, window=5000):
    if window < 1:
        raise ValueError('window must be positive')
    size = path.stat().st_size
    sha = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            sha.update(chunk)
        f.seek(max(0, size - window))
        tail = f.read(window)
    return {'name': path.name, 'size': size, 'sha256': sha.hexdigest(),
            'tail_bytes': len(tail), 'tail_md5': hashlib.md5(tail, usedforsecurity=False).hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--files', type=Path, nargs='+', required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    output = args.output.resolve()
    paths = [x.resolve() for x in args.files]
    workspace = Path(__file__).resolve().parents[1]
    if output in paths or workspace not in output.parents:
        p.error('output must be inside the project workspace and must not overwrite an input')
    result = {'method': 'SHA-256 full file and MD5 of last 5000 bytes for Director detection',
              'files': [fingerprint(path) for path in paths]}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('Fingerprinted', len(paths), 'files; report:', output)


if __name__ == '__main__':
    main()
