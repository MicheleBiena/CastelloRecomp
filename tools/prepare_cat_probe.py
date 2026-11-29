#!/usr/bin/env python3
"""Prepare an isolated cat-audio path experiment using user-supplied game data."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def prepare(source, workspace, target):
    source, workspace, target = source.resolve(), workspace.resolve(), target.resolve()
    if not source.is_dir() or not workspace.is_dir():
        raise ValueError('source and workspace must already exist')
    if workspace not in target.parents or source == target or source in target.parents or target in source.parents:
        raise ValueError('target must be a separate directory inside workspace')
    if target.exists():
        raise FileExistsError('target already exists; choose a new experiment directory')
    english = source / 'CASTELLO' / 'SUONI' / 'ENG' / 'SCENA2' / 'GATTO.AIF'
    portuguese = source / 'CASTELLO' / 'SUONI' / 'ITA' / 'SCENA2' / 'GATTO.AIF'
    if not english.is_file() or not portuguese.is_file():
        raise ValueError('expected both language versions of GATTO.AIF')
    source_hash = digest(english)
    if source_hash != digest(portuguese):
        raise ValueError('language files differ: automatic alias would be ambiguous')
    if (source / 'SCENA2' / 'GATTO.AIF').exists():
        raise FileExistsError('alias would overwrite an existing source file')
    # No source files are modified. A whole copy is necessary to isolate a running game.
    shutil.copytree(source, target)
    alias = target / 'SCENA2' / 'GATTO.AIF'
    if alias.exists():
        raise FileExistsError('alias already exists in copied media; refusing to overwrite')
    alias.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(english, alias)
    if digest(alias) != source_hash:
        raise RuntimeError('alias hash mismatch')
    return {'experiment': 'identical cat-audio fallback alias',
            'sha256': source_hash, 'alias': alias.relative_to(target).as_posix(),
            'source_candidates': ['CASTELLO/SUONI/ENG/SCENA2/GATTO.AIF',
                                  'CASTELLO/SUONI/ITA/SCENA2/GATTO.AIF'],
            'scope': 'temporary experimental game copy; no original media changed'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    manifest = args.manifest.resolve()
    if args.workspace.resolve() not in manifest.parents or args.target.resolve() in manifest.parents:
        parser.error('manifest must be in workspace and outside target')
    if manifest.exists():
        parser.error('manifest already exists')
    result = prepare(args.source, args.workspace, args.target)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Prepared', args.target, 'alias SHA-256', result['sha256'])


if __name__ == '__main__':
    main()
