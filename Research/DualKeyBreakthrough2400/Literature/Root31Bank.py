"""Discovery: index local certificate files for just the named (31,2) forests."""
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent;R=HERE.parents[1];O=R/'AstraFinalAfternoon2400'/'Overnight31Two'; W=O/'Work'
def fetch(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def maps(obj):
 if isinstance(obj,dict):return [m for m in (obj.get('ecpp'),obj.get('extra'),obj) if isinstance(m,dict)]
 if isinstance(obj,list) and obj and isinstance(obj[0],list) and len(obj[0])==5 and isinstance(obj[0][0],int):return [{str(obj[0][0]):obj}]
 return []
def go():
 need=set();fs=list(W.glob('Best*.json')); fs+= [R/'UnifiedEvening2400'/'Hybrid'/'StatesV2-31.json.gz']; key=lambda tr:need.update(str(q) for q,p in tr['owners'] if q>=2**64)
 for p in fs:
  obj=fetch(p)
  for row in obj.get('trees',[obj]):key(row)
 wanted=set(need);out={};files=[R/'UnifiedEvening2400'/'Hybrid'/'StatesV2-31.json.gz',O/'EcppGen.json'];files+=sorted(R.rglob('*.json.gz'),key=lambda p:(p.parent.name=='ECPP',-p.stat().st_size));files+=list(R.rglob('*.json'))
 for p in files:
  if 'DualKeyBreakthrough2400' in p.parts:continue
  try:obj=fetch(p)
  except (ValueError,OSError):continue
  for d in maps(obj):
   for q in need.intersection(d):
    v=d[q]
    if isinstance(v,list) and v and isinstance(v[0],list) and len(v[0])==5 and str(v[0][0])==q:
     out[q]=p.relative_to(R).as_posix();need.remove(q)
  if not need:break
 print('need,found,missing',len(wanted),len(out),len(need),flush=True);(HERE/'Root31Bank.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':go()
