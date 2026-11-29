#!/usr/bin/env python3
"""Prune regenerable ScummVM per-frame dumps; default is a dry run.

Only MovieScript-N PNGs under work/scummvm/**/dumps are considered. Logs,
user screenshots, the first and last frame of each series, and reference frames
listed below are retained. Run from this project with --apply to delete.
"""
import argparse
import collections
import re
from pathlib import Path

FRAME = re.compile(r'^(.*-MovieScript-)(\d+)\.png$', re.I)
PINNED = {
    'CASTELLO-SCELTA.DIR-MovieScript-200.png',
    'CASTELLO-SCENA2A.DIR-MovieScript-100.png',
    'CASTELLO-SCENA2B.DIR-MovieScript-200.png',
    'CASTELLO-BIVIO.DIR-MovieScript-20.png',
    'CASTELLO-BIVIO3.DIR-MovieScript-20.png',
    'CASTELLO-SC2BDA5.DIR-MovieScript-20.png',
    'CASTELLO-BIVIO3.DIR-MovieScript-100.png',
    'CASTELLO-BIVIO4.DIR-MovieScript-100.png',
    'CASTELLO-SCENA5.DIR-MovieScript-100.png',
    'CASTELLO-grillox.DIR-MovieScript-100.png',
    'CASTELLO-grillox.DIR-MovieScript-300.png',
    'CASTELLO-SCENA2A.DIR-MovieScript-1.png',
}


def candidates(root):
    root = root.resolve()
    groups = collections.defaultdict(list)
    for path in root.rglob('*.png'):
        resolved = path.resolve()
        if root not in resolved.parents or path.is_symlink() or path.parent.name.casefold() != 'dumps':
            continue
        match = FRAME.match(path.name)
        if match:
            groups[(path.parent, match.group(1).casefold())].append((int(match.group(2)), path))
    remove = []
    for group in groups.values():
        group.sort(key=lambda item: item[0])
        for _, path in group[1:-1]:
            if path.name not in PINNED:
                remove.append(path)
    return sorted(remove)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    workspace = Path(__file__).resolve().parents[1]
    work_dir = (workspace / 'work').resolve()
    root = (work_dir / 'scummvm').resolve()
    if workspace not in work_dir.parents or work_dir not in root.parents:
        raise SystemExit('refusing a work directory outside the project workspace')
    if not root.is_dir():
        raise SystemExit('work/scummvm does not exist')
    files = candidates(root)
    size = sum(p.stat().st_size for p in files)
    print(('Removing' if args.apply else 'Would remove'), len(files), 'frames;', round(size / 1048576, 1), 'MiB')
    if args.apply:
        for path in files:
            resolved = path.resolve()
            if root not in resolved.parents or path.is_symlink():
                raise RuntimeError('refusing path outside ScummVM work tree')
            path.unlink()


if __name__ == '__main__':
    main()
