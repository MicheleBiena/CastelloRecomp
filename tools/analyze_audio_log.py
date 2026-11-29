#!/usr/bin/env python3
"""Summarize audio events in a local ScummVM Director diagnostic log."""
import argparse
import collections
import json
import re
from pathlib import Path

SUONA = re.compile(r'call:suona\([^\r\n]*?"([^"\\/]+\.(?:aif|aiff|aifc|wav))"\)', re.I)
RESOLVED = re.compile(r'\b(?:findAbsolutePath|findPath)\(\): resolved "([^"]+)" -> "([^"]+)"', re.I)
FAILED = re.compile(r'WARNING: Failed to open ([^!\r\n]+)!', re.I)
AUDIO = re.compile(r'\.(?:aif|aiff|aifc|wav)$', re.I)


def summarize(lines):
    calls, resolved, failed = collections.Counter(), collections.Counter(), collections.Counter()
    for line in lines:
        m = SUONA.search(line)
        if m:
            calls[m.group(1).casefold()] += 1
        m = RESOLVED.search(line)
        if m and AUDIO.search(m.group(2)):
            resolved[(m.group(1), m.group(2))] += 1
        m = FAILED.search(line)
        if m and AUDIO.search(m.group(1)):
            failed[m.group(1)] += 1
    return {'suona_calls_by_filename': dict(sorted(calls.items())),
            'resolved_audio': [{'requested': a, 'resolved': b, 'count': n} for (a, b), n in sorted(resolved.items())],
            'failed_audio': [{'requested': a, 'count': n} for a, n in sorted(failed.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    log, output = args.log.resolve(), args.output.resolve()
    if log == output:
        parser.error('output must differ from input log')
    with log.open(encoding='utf-8', errors='replace') as f:
        result = summarize(f)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('suona names:', len(result['suona_calls_by_filename']), 'resolved:', len(result['resolved_audio']),
          'failed:', len(result['failed_audio']), 'report:', output)


if __name__ == '__main__':
    main()
