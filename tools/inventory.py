#!/usr/bin/env python3
"""Read-only CD inventory and structural survey; writes reports only to --output."""
import argparse, aifc, collections, datetime, hashlib, json, math, re, struct
from pathlib import Path

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()

def audio(p):
 try:
  with aifc.open(str(p),'rb') as f:
   n=f.getnframes(); rate=f.getframerate()
   return dict(channels=f.getnchannels(),sample_rate=rate,bits=f.getsampwidth()*8,frames=n,duration_seconds=round(n/rate,6) if rate else None,codec=f.getcomptype().decode('ascii','replace'))
 except Exception as e: return {'error':str(e)}

def classify(b,ext):
 if b[:4]==b'FORM' and b[8:12] in (b'AIFF',b'AIFC'): return b[8:12].decode()
 if b[:4] in (b'RIFX',b'XFIR') and b[8:12] in (b'MV93',b'39VM',b'MC95',b'59CM'): return 'Director '+b[:4].decode()+' '+b[8:12].decode()
 if b[:2]==b'MZ': return 'DOS/Windows executable (MZ)'
 if ext.lower()=='.pct' and len(b)>=524 and b[:512]==bytes(512): return 'PICT candidate (512-byte header; unverified)'
 if ext.lower() in ('.ini','.inf'): return 'configuration text (extension)'
 return 'unknown'

def chunks(b):
 if b[:4] not in (b'RIFX', b'XFIR') or len(b)<76: return None
 little=b[:4]==b'XFIR'; order='<' if little else '>'
 if b[44:48] != (b'pamm' if little else b'mmap'): return {'error':'mmap not at expected offset'}
 length=struct.unpack_from(order+'I',b,48)[0]; head,entry,count,used=struct.unpack_from(order+'HHII',b,52)
 if head<24 or entry<20 or used>count or 52+head+entry*count>len(b) or head+entry*count>length: return {'error':'invalid mmap bounds'}
 tags=collections.Counter(); invalid=0; mismatched=0; config_versions=[]
 for i in range(used):
  pos=52+head+entry*i; raw=b[pos:pos+4]; tag=(raw[::-1] if little else raw).decode('latin1'); size,offset=struct.unpack_from(order+'II',b,pos+4)
  if tag not in ('free','junk'):
   if offset+8+size>len(b): invalid+=1
   elif b[offset:offset+4]!=raw: mismatched+=1
  if tag=='VWCF' and size>=38 and offset+8+size<=len(b): config_versions.append({'length':size,'format_version':struct.unpack_from('>H',b,offset+10)[0],'version_field':struct.unpack_from('>H',b,offset+8+36)[0]})
  tags[tag]+=1
 return {'config_versions':config_versions,'mmap_capacity':count,'mmap_used':used,'tags':dict(sorted(tags.items())),'out_of_bounds_entries':invalid,'tag_mismatches':mismatched}

def exe_info(b):
 n=struct.unpack_from('<I',b,60)[0]; d={'new_header_offset':n,'signature':b[n:n+4].hex(),'file_size':len(b)}
 if b[n:n+2]==b'NE':
  u16=lambda off:struct.unpack_from('<H',b,n+off)[0]
  d.update(format='NE',target_os=b[n+0x36],segments=u16(0x1c),module_references=u16(0x1e),resource_table_offset=n+u16(0x24),resident_name_table_offset=n+u16(0x26))
  modules=[]; mod=n+u16(0x28); names=n+u16(0x2a)
  for i in range(u16(0x1e)):
   pos=names+struct.unpack_from('<H',b,mod+i*2)[0]; ln=b[pos]; modules.append(b[pos+1:pos+1+ln].decode('latin1'))
  d['imported_modules']=modules
 for s in (b'RIFX',b'XFIR',b'RIFF',b'PJ93',b'PJ95',b'Macromedia',b'Director'):
  d[s.decode()+'_offsets']=[m.start() for m in re.finditer(re.escape(s),b)]
 d['last_u32_le']=struct.unpack_from('<I',b,len(b)-4)[0]
 return d

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--source',type=Path,required=True); ap.add_argument('--iso',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
 root=a.source.resolve(); out=a.output.resolve()
 if out==root or root in out.parents: raise SystemExit('Output must be outside source tree')
 out.mkdir(parents=True,exist_ok=True); files=[]; movies={}; lang={}; refs={}
 for p in sorted(x for x in root.rglob('*') if x.is_file()):
  rel=p.relative_to(root).as_posix(); b=p.read_bytes(); ext=p.suffix.lower(); fmt=classify(b,ext); st=p.stat()
  item={'path':rel,'name':p.name,'extension':ext,'size':st.st_size,'modified_utc':datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest(),'magic_hex':b[:32].hex(),'format':fmt,'possible_function':{' .dir':'movie'}.get(' '+ext, {' .aif':'audio',' .pct':'image candidate',' .exe':'projector',' .ini':'configuration',' .inf':'configuration'}.get(' '+ext,'unknown'))}
  item['extension_anomaly']=((ext=='.aif' and fmt not in ('AIFF','AIFC')) or (ext=='.dir' and not fmt.startswith('Director')) or (ext=='.pct' and not fmt.startswith('PICT')))
  if fmt in ('AIFF','AIFC'): item['audio']=audio(p)
  if ext=='.dir':
   movies[rel]=chunks(b)
   refs[rel]={s.decode():len(re.findall(re.escape(s),b,re.I)) for s in (b'SUONI',b'ITA',b'ENG',b'XObject',b'Xtra',b'on mouseUp',b'on exitFrame')}
  files.append(item)
  parts=Path(rel).parts
  if len(parts)>=4 and parts[1].upper()=='SUONI' and parts[2].upper() in ('ITA','ENG'):
   lang.setdefault('/'.join(parts[3:]).casefold(),{})[parts[2].lower()]=rel
 iso={'name':a.iso.name,'size':a.iso.stat().st_size,'sha256':sha(a.iso)}
 lookup={x['path']:x for x in files}; pairs=[]
 for key,v in sorted(lang.items()):
  pt=lookup.get(v.get('ita')); en=lookup.get(v.get('eng'))
  pairs.append({'relative_key':key,'pt_source_ita':v.get('ita'),'en_source_eng':v.get('eng'),'identical_sha256':pt['sha256']==en['sha256'] if pt and en else None})
 data={'source_label':root.name,'iso':iso,'files':files,'director_movies':movies,'reference_counts':refs,'language_pairs':pairs,'executable':exe_info((root/'CASTELO.EXE').read_bytes())}
 (out/'inventory.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 groups={}
 for field in ('extension','format','possible_function'):
  c=collections.defaultdict(lambda:[0,0])
  for f in files: c[f[field]][0]+=1;c[f[field]][1]+=f['size']
  groups[field]=dict(sorted(c.items()))
 dirs=collections.defaultdict(lambda:[0,0])
 for f in files:
  k=str(Path(f['path']).parent).replace('\\','/');dirs[k][0]+=1;dirs[k][1]+=f['size']
 lines=['# Inventario locale','',f"File: {len(files)}; byte: {sum(f['size'] for f in files)}",f"ISO: {iso['name']} ({iso['size']} byte), SHA-256 `{iso['sha256']}`",'', 'Le identificazioni sono basate sulle firme indicate; PICT resta un candidato. I metadati dettagliati e l’elenco completo sono nel JSON.']
 for key,g in list(groups.items())+[('directory',dict(sorted(dirs.items())))]:
  lines += ['',f'## {key}','','| Gruppo | File | Byte |','|---|---:|---:|']+[f'| {k or "(nessuna)"} | {v[0]} | {v[1]} |' for k,v in g.items()]
 lines+=['','## Lingue',f"Chiavi: {len(pairs)}; coppie: {sum(bool(x['pt_source_ita'] and x['en_source_eng']) for x in pairs)}; solo ITA: {sum(bool(x['pt_source_ita'] and not x['en_source_eng']) for x in pairs)}; solo ENG: {sum(bool(x['en_source_eng'] and not x['pt_source_ita']) for x in pairs)}; identiche: {sum(x['identical_sha256'] is True for x in pairs)}.", 'Mappatura completa e metadati audio nel JSON; corrispondenza per percorso e nome, non verifica semantica.']
 (out/'inventory.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 print(f'{len(files)} files, {len(movies)} DIR, {len(pairs)} language keys; ISO SHA256 {iso["sha256"]}')
if __name__=='__main__': main()
