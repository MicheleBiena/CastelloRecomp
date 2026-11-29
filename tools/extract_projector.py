#!/usr/bin/env python3
"""Extract an embedded Director 5 movie from a PJ95/59JP Windows projector."""
import argparse, hashlib, json, struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('projector',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
if a.output.resolve() == a.projector.resolve(): raise SystemExit('Output must differ from source projector')
b=a.projector.read_bytes()
start=struct.unpack_from('<I',b,len(b)-4)[0]
if b[start:start+4]!=b'59JP': raise SystemExit('No supported 59JP trailer')
container=struct.unpack_from('<I',b,start+4)[0]
if b[container:container+4]!=b'XFIR' or b[container+8:container+12]!=b'LPPA': raise SystemExit('Unknown application container')
size=struct.unpack_from('<I',b,container+4)[0]+8; end=container+size
if end>len(b)-4: raise SystemExit('Truncated application container')
# Its first complete nested XFIR/39VM is located using bounds and form, not a blind signature alone.
candidates=[]
for i in range(container+12,end-12):
 if b[i:i+4]==b'XFIR' and b[i+8:i+12]==b'39VM':
  n=struct.unpack_from('<I',b,i+4)[0]+8
  if i+n<=end: candidates.append((i,n))
if len(candidates)!=1: raise SystemExit(f'Expected one embedded movie, found {len(candidates)}')
o,n=candidates[0]; data=b[o:o+n];a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(data)
print(json.dumps({'projector_sha256':hashlib.sha256(b).hexdigest(),'container_offset':container,'movie_offset':o,'movie_size':n,'movie_sha256':hashlib.sha256(data).hexdigest()},indent=2))
