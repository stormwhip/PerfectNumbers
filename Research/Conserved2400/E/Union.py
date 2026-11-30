"""Certify exact surviving-pair union; root Q and orthogonal R files must never be added as independent counts."""
import sys,json,ast
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));from FourGrid import G,child_domain,T,Q,FACT,calc,prime,sig

def parse():
 grid={}
 for line in (here/'FourGrid.txt').read_text(encoding='utf-8-sig').splitlines():
  _,u,k,proof=line.split();grid[(int(u),int(k))]=proof
 return grid

def scope(full=False):
 from Support import run as support
 q=Q[4];r=Q[24];assert prime(q) and prime(r) and sig(T,24)%q==0;FACT[24]=sorted(set(FACT[24]+FACT[4]));p0=[(7,34),(T,24)];opts,tail=child_domain(p0,(19,),q);assert tail==63
 axis={};grid=parse();res={};old=0;allcells=0
 extra={(int(x.split()[1]),int(x.split()[2])) for x in (here/'SplitCells.txt').read_text(encoding='utf-8-sig').splitlines() if x.startswith('SPLIT ') and x.endswith(' True')}
 for line in (here/'AxisQ.txt').read_text(encoding='utf-8-sig').splitlines():
  _,u,z=line.split();axis[int(u)]=z
 for rec in map(json.loads,G.read_text(encoding='utf-8-sig').splitlines()):
  u=rec['h'];rows,t=child_domain(opts[str(u)],(19,),r);assert t==rec['tail'] and set(map(int,rows))==set(rec['remain']+rec['excluded']+rec['inherited']);allcells+=len(rows)
  if u in (21,22,24,28):continue
  old+=len(rec['remain']);res[u]=[];z=axis[u]
  if z!='None':
   if full:assert str(calc(24,u,opts[str(u)]))==z
   continue
  for k in rec['remain']:
   if (u,k)==(10,18):
    if full:assert support(24,k,(3,5,11,13),rows=rows[str(k)])
   elif (u,k) in extra:
    if full:assert support(24,k,(3,5,11,13,17),rows=rows[str(k)])
   elif grid.get((u,k),'None')!='None':
    if full:assert str(calc(24,u,rows[str(k)]))==grid[u,k]
   else:res[u].append(k)
 assert old==385 and allcells==632 and {u:v for u,v in res.items() if v}=={1:[4,12,16,18,22,28,30],4:[1,4,6,12,16,18,22,28,30],6:[4,18,22]}
 print('AFTER',res,'pairs',sum(map(len,res.values())),'delta',old-sum(map(len,res.values())),flush=True);return res
if __name__=='__main__':
 assert __debug__;scope('--full' in sys.argv)
