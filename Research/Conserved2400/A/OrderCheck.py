"""Strict integer replay with signed 7-price, full ordinary tails and exact root enumeration."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *
ps=tuple(p for p in range(5,10000,2) if p not in (7,19) and prime(p));roots=tuple(x for x in ps if x<=73);X=7**906;B=10**2400
@cache
def au(fixed,lo):
 fx=dict(fixed);a=F(7,6)*prod(F(sigma(p,h),p**h) for p,h in fx.items());m=X*prod(p**h for p,h in fx.items())
 for p in ps:
  if p<=lo or p in fx:continue
  m*=p*p
  if m>B*p:return a
  a*=F(p,p-1)
 raise ValueError('sieve range')

def run(budget,kind='net',detail=False):
 labels=set();cnt=split=0;mins=[]
 def w(t,fs,fx,r):
  nonlocal cnt,split
  cnt+=1;bs=fs|fx.keys();labels.update(bs);v=prod(price(p,h) for p,h in fx.items())*prod(bare(p) for p in fs);v0=prod(p**h for p,h in fx.items())*prod(p*p for p in fs)
  if t is True:
   I=lambda p,h:F(sigma(p,h),p**h)
   impossible=19 in bs or 3 in bs or any(p<r for p in bs) or I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)>2 or (not fs and au(tuple(sorted(fx.items())),r)<2)
   if impossible:return (F(B+1),B+1)
   return (v,v0)
  assert isinstance(t,dict);p=t['p'];H=t['stop'];assert p in fs and H>=2 and H%2==0 and set(map(int,t['row']))==set(range(2,H,2));split+=1
  lo=v*F(p**(H-2),(H+1)**2);L0=v0*p**(H-2)
  for hh,(ds,ch) in t['row'].items():
   h=int(hh);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in ds)
   ll,l0=w(ch,(fs|set(ds))-{p}-fx.keys(),{**fx,p:h},r);lo=min(lo,ll);L0=min(L0,l0)
  return lo,L0
 assert au((),73)<2
 for r in roots:
  l,l0=w(json.loads((P/f'Ord{kind}{budget}-{r}.json').read_text()),{r},{},r);assert l>10**(budget if kind=='net' else 73) and l0>10**budget;mins.append((l,l0))
 if detail:return dict(zip(roots,mins))
 print('ordered',budget,'nodes/splits/labels',cnt,split,len(labels),'max Euler s',max(v(p+1) for p in labels if p%4==1),'max cubic depth',max(v(p*p+p+1) for p in labels));return labels
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 run(int(sys.argv[1]) if len(sys.argv)>1 else 160,sys.argv[2] if len(sys.argv)>2 else 'net')
