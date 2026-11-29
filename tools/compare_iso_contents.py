#!/usr/bin/env python3
"""Compare every regular file in an ISO archive against a directory, by SHA-256."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


def sha_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def parse_listing(text):
    files = []
    for line in text.splitlines():
        fields = line.split(None, 8)
        if len(fields) != 9:
            raise ValueError('Unexpected tar listing entry: ' + repr(line))
        kind = fields[0][0]
        if kind == 'd':
            continue
        if kind != '-':
            raise ValueError('Unsupported non-regular archive entry: ' + repr(line))
        try:
            size = int(fields[4])
        except ValueError as e:
            raise ValueError('Unexpected tar size: ' + repr(line)) from e
        name = fields[8].removeprefix('./').replace('\\', '/')
        parts = name.split('/')
        if not name or any(part in ('', '.', '..') for part in parts):
            raise ValueError('Unsafe or unexpected archive path: ' + repr(name))
        files.append((name, size))
    return files


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--iso', type=Path, required=True)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    iso, source, output = a.iso.resolve(), a.source.resolve(), a.output.resolve()
    if not iso.is_file() or not source.is_dir():
        p.error('ISO and source directory must exist')
    if output == iso or source in output.parents:
        p.error('output must not overwrite the ISO or be inside source')
    listing = subprocess.run(['tar', '-tvf', str(iso)], capture_output=True, check=True)
    entries = parse_listing(listing.stdout.decode('utf-8', errors='strict'))
    lookup = {}
    for f in source.rglob('*'):
        if f.is_file():
            key = f.relative_to(source).as_posix().casefold()
            if key in lookup:
                raise ValueError('Case-insensitive duplicate in source: ' + key)
            lookup[key] = f
    keys = [name.casefold() for name, _ in entries]
    if len(keys) != len(set(keys)):
        raise ValueError('Case-insensitive duplicate in archive')
    results = []
    with tempfile.TemporaryFile() as errors:
        proc = subprocess.Popen(['tar', '-xOf', str(iso)], stdout=subprocess.PIPE, stderr=errors)
        try:
            for name, size in entries:
                h, remaining = hashlib.sha256(), size
                while remaining:
                    chunk = proc.stdout.read(min(1024 * 1024, remaining))
                    if not chunk:
                        raise ValueError('Archive stream ended during ' + name)
                    h.update(chunk)
                    remaining -= len(chunk)
                file = lookup.get(name.casefold())
                iso_hash = h.hexdigest()
                local_hash = sha_file(file) if file else None
                results.append({'path': name, 'iso_size': size, 'iso_sha256': iso_hash,
                                'local_size': file.stat().st_size if file else None,
                                'local_sha256': local_hash, 'match': (size == file.stat().st_size and iso_hash == local_hash) if file else False})
            if proc.stdout.read(1):
                raise ValueError('Unexpected trailing data in archive stream')
            code = proc.wait()
            if code:
                errors.seek(0)
                raise RuntimeError('tar extraction failed: ' + errors.read().decode('utf-8', 'replace'))
        finally:
            proc.stdout.close()
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    missing = sorted(set(lookup) - set(keys))
    result = {'method': 'libarchive tar -tvf and tar -xOf; regular files, SHA-256, case-insensitive paths',
              'archive_files': len(entries), 'local_files': len(lookup),
              'matched': sum(x['match'] for x in results), 'only_local': missing, 'files': results}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('ISO files:', len(entries), 'matching:', result['matched'], 'only local:', len(missing))
    if result['matched'] != len(entries) or missing:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
