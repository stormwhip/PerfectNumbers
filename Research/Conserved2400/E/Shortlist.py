"""Build or cold-check a frozen subset of strict results. No exploratory output is trusted by verification."""
from pathlib import Path
import sys,re,json,ast
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));from AllHeads import *
D=Path(__file__).resolve().parent
from Quick import known
from Single42 import old as old42,certificate

def build():
 out={str(f):{} for f in known}
 for f in known:
  p=D/f'H{f}.txt'
  for s in (p.read_text(encoding='utf-8-sig').splitlines() if p.exists() else []):
   _,_,k,w=s.split()
   if w!='None':out[str(f)][k]=['donor52',w]
 for s in (D/'Quick.txt').read_text(encoding='utf-8-sig').splitlines():
  _,f,ks=s.split(' ',2)
  for k in ast.literal_eval(ks):out[f][str(k)]=['over','abundance']
 for s in (D/'Probe.log').read_text(encoding='utf-16').splitlines():
  if s.startswith('WIN '):
   _,f,k,w,b=s.split()
   if int(k) not in known[int(f)]:out[f].setdefault(k,['donor78',w])
 out['4']['12']=['support','split']
 return out

def check_axis(out):
 from Quick import test as overq
 import Cross
 import Support
 for fs,rows in out.items():
  f=int(fs);q=Q[f];assert prime(q) and prime(T) and sig(7,34)%T==0;opts,tail=child_domain([(7,34),(T,f)],(19,),q);assert all(str(int(k)) in opts and int(k) not in known[f] for k in rows)
  for k,(kind,v) in rows.items():
   pk=opts[k]
   if kind=='donor52':assert str(calc(f,int(k),pk))==v
   elif kind=='over':assert overq(pk)
   elif kind=='donor78':Cross.tr=tr;assert run(f,int(k),pk)
   elif kind=='support':assert (f,k)==(4,'12') and Support.run(f,int(k))
   else:raise ValueError(kind)
  print('AXIS PASS',f,len(rows),'remain',sorted(set(map(int,opts))-set(known[f])-set(map(int,rows))),flush=True)
if __name__=='__main__':
 assert __debug__;file=D/'Axis.json'
 if '--freeze' in sys.argv:file.write_text(json.dumps(build(),indent=1)+'\n',encoding='utf8')
 else:
  base=json.loads(file.read_bytes());extra=json.loads((D/'Additional.json').read_bytes())
  for f in base:assert not set(base[f]) & set(extra[f])
  if '--extra' in sys.argv:check_axis(extra)
  else:check_axis({f:base[f]|extra[f] for f in base})
