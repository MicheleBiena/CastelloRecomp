#!/usr/bin/env python3
"""Run ProjectorRays against copies, keeping proprietary outputs local."""
import argparse, hashlib, json, shutil, subprocess
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--source', type=Path, required=True, help='directory containing DIR files')
p.add_argument('--rays', type=Path, required=True)
p.add_argument('--work', type=Path, required=True)
a = p.parse_args()
source, work, exe = a.source.resolve(), a.work.resolve(), a.rays.resolve()
if work == source or source in work.parents:
    raise SystemExit('work must be outside the source tree')
inp, out = work / 'input', work / 'output'
inp.mkdir(parents=True, exist_ok=True)
out.mkdir(parents=True, exist_ok=True)
results = []
for movie in sorted(source.glob('*.DIR')):
    copied = inp / movie.name
    shutil.copyfile(movie, copied)
    dest = out / movie.stem
    dest.mkdir(exist_ok=True)
    command = [str(exe), 'decompile', str(copied), '-o', str(dest), '--dump-scripts']
    try:
        run = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
        row = {'file': movie.name, 'sha256': hashlib.sha256(copied.read_bytes()).hexdigest(),
               'exit': run.returncode, 'ls': len(list(dest.rglob('*.ls'))),
               'lasm': len(list(dest.rglob('*.lasm'))), 'stderr': run.stderr}
    except subprocess.TimeoutExpired:
        row = {'file': movie.name, 'exit': None, 'error': 'timeout'}
    results.append(row)
(work / 'results.json').write_text(json.dumps(results, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('movies:', len(results), 'successful:', sum(x['exit'] == 0 for x in results),
      'failed:', sum(x['exit'] != 0 for x in results))
if any(x['exit'] != 0 for x in results):
    raise SystemExit(1)
