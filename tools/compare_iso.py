#!/usr/bin/env python3
"""Compare archive path listing against extracted tree; does not verify bytes."""
import argparse,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--iso',required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if a.output.resolve() == Path(a.iso).resolve() or a.source.resolve() in a.output.resolve().parents: raise SystemExit('Output must be outside source tree and differ from ISO')
r=subprocess.run(['tar','-tf',a.iso],capture_output=True,text=True,encoding='utf-8',errors='surrogateescape')
if r.returncode: raise SystemExit(r.stderr)
archive={x.replace('\\','/').rstrip('/').removeprefix('./') for x in r.stdout.splitlines() if x not in ('.','./') and not x.endswith('/')}
local={x.relative_to(a.source).as_posix() for x in a.source.rglob('*') if x.is_file()}
# libarchive's tar lists directories without a trailing slash. Filter archive ancestors.
ancestors={str(Path(x).parent).replace('\\','/') for x in archive}
archive={x for x in archive if x not in ancestors}
fold=lambda xs:{x.casefold():x for x in xs}
aidx,lidx=fold(archive),fold(local)
out={'method':'tar -tf; case-insensitive path comparison only; contents not compared','iso_files':len(archive),'local_files':len(local),'only_iso':[aidx[x] for x in sorted(aidx.keys()-lidx.keys())],'only_local':[lidx[x] for x in sorted(lidx.keys()-aidx.keys())]}
a.output.write_text(json.dumps(out,indent=2,ensure_ascii=True)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=True))
