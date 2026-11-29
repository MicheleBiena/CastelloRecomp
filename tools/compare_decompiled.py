#!/usr/bin/env python3
"""Compare ProjectorRays script dumps without copying script text into reports."""
import argparse
from pathlib import Path
from prepare_lingo_probe import FILES


def compare(original, modified):
    problems = []
    total = 0
    expected_changed = 0
    for filename, spec in FILES.items():
        movie = Path(filename).stem
        before = original / movie / movie / 'casts'
        after = modified / movie / movie / 'casts'
        if not before.is_dir() or not after.is_dir():
            problems.append(movie + ': missing decompiler output directory')
            continue
        a = {p.relative_to(before).as_posix(): p for p in before.rglob('*.ls')}
        b = {p.relative_to(after).as_posix(): p for p in after.rglob('*.ls')}
        total += len(a)
        for name in sorted(a.keys() ^ b.keys()):
            problems.append(movie + ': missing or extra script: ' + name)
        expected = {'Internal/ScoreScript ' + str(k) + '.ls': v for k, v in spec['ids'].items()}
        for name in sorted(a.keys() & b.keys()):
            old = a[name].read_text(encoding='utf-8', errors='strict').splitlines()
            new = b[name].read_text(encoding='utf-8', errors='strict').splitlines()
            if name in expected:
                needle = ('sound playFile 2, "c:\\castle\\cd\\scena2\\' + expected[name] + '"').casefold()
                matches = [i for i, line in enumerate(old) if line.strip().casefold() == needle]
                if len(matches) != 1:
                    problems.append(movie + ': unexpected source handler: ' + name)
                elif old[:matches[0]] + old[matches[0] + 1:] != new:
                    problems.append(movie + ': unexpected change: ' + name)
                else:
                    expected_changed += 1
            elif old != new:
                problems.append(movie + ': unexpected change: ' + name)
        for name in expected.keys() - a.keys():
            problems.append(movie + ': missing expected handler: ' + name)
    return {'scripts': total, 'expected_changed': expected_changed, 'problems': problems}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--modified', type=Path, required=True)
    args = p.parse_args()
    a, b = args.original.resolve(), args.modified.resolve()
    if not a.is_dir() or not b.is_dir() or a == b:
        p.error('provide two different existing decompiler output directories')
    result = compare(a, b)
    print('Scripts:', result['scripts'], 'expected changes:', result['expected_changed'], 'problems:', len(result['problems']))
    for problem in result['problems']:
        print(problem)
    if result['problems'] or result['expected_changed'] != sum(len(x['ids']) for x in FILES.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
