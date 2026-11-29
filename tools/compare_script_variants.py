#!/usr/bin/env python3
"""Compare specific Director script variants without exporting script contents."""
import argparse
from pathlib import Path

PAIRS = [
    ('SCENA2A', 'ScoreScript 176.ls', 'SCENA2A', 'ScoreScript 260.ls'),
    ('SCENA2A', 'ScoreScript 182.ls', 'SCENA2A', 'ScoreScript 261.ls'),
    ('SCENA2B', 'ScoreScript 166.ls', 'SC2BDA5', 'ScoreScript 166.ls'),
    ('SCENA2B', 'ScoreScript 177.ls', 'SC2BDA5', 'ScoreScript 177.ls'),
    ('SCENA2B', 'MovieScript 60.ls', 'SC2BDA5', 'MovieScript 60.ls'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scripts', type=Path, required=True, help='ProjectorRays local output root')
    a = parser.parse_args()
    root = a.scripts.resolve()
    failures = 0
    for left_movie, left_name, right_movie, right_name in PAIRS:
        left = root / left_movie / left_movie / 'casts' / 'Internal' / left_name
        right = root / right_movie / right_movie / 'casts' / 'Internal' / right_name
        if not left.is_file() or not right.is_file():
            print('MISSING:', left_movie, left_name, right_movie, right_name)
            failures += 1
            continue
        same = left.read_bytes() == right.read_bytes()
        print(left_movie, left_name, '<->', right_movie, right_name, ':', 'identical' if same else 'different')
        failures += not same
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
