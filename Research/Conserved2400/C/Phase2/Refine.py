from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *

def refine(n,rec):
 out={}
 for a,row in rec.items():
  if row[0]!='open':continue
  pres=[z for j,z in enumerate(SM) if int(a)>>j&1];absent=[z for z in SM if z not in pres];best=None
  for w in [(),(3,),(13,),(31,),(3,13,31),(3,13,31,67)]:
   tag,g,co=supported(n,pres,absent,refine=True,weights=w);best=[tag,g,co,w] if best is None or tag!='open' or g>best[1] else best
   if tag!='open':break
  out[a]=best
 return out
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);file=sys.argv[1];d=json.loads((HERE/file).read_bytes());r={}
 for n,rec in d.items():
  if not any(row[0]=='open' for row in rec.values()):continue
  r[n]=refine(n,rec);print(n,[a for a,v in r[n].items() if v[0]=='open'],flush=True)
 (HERE/('Refine'+file)).write_text(json.dumps(r))
