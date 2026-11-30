"""No-three small-s Euler coverage. All caps justified at the exact location before use."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from OrderCheck import *
from CheckLinear import four

def run():
 four(11);ct=st=nm=0
 def walk(t,fs,fx,r,q):
  nonlocal ct,st,nm
  ct+=1;bs=fs|fx.keys();v0=prod(price(p,h) for p,h in fx.items())*prod(bare(p) for p in fs)
  avail={p for p in fs if p%4==1} if not q else set();v0*=min([F(1)]+[price(p,1)/bare(p) for p in avail]);cap=10**55 if q else 10**65
  if q:assert v(q+1)<=115
  if t is True:
   I=lambda p,h:F(sigma(p,h),p**h)
   ab=I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)*min([F(1)]+[I(p,1)/I(p,2) for p in avail]);assert v0>cap or 19 in bs or 3 in bs or any(p<r for p in bs) or ab>2 or (not fs and au(tuple(sorted(fx.items())),r)<2);return
  if 'second' in t:
   nm+=1;assert fx=={13:1} and not fs and q==r==13 and au(((13,1),),107)<2;opts=set(p for p in ps if 13<p<=107);assert set(map(int,t['second']))==opts
   for p in opts:walk(t['second'][str(p)],{p},fx,r,q)
   return
  p=t['p'];H=t['stop'];st+=1;assert p in fs and H%2==0 and H>=2 and v0*p**(H-2)>cap*(H+1)**2
  assert set(map(int,t['row']))==set(range(2,H,2))|({1} if p in avail else set())
  for hh,(ds,ch) in t['row'].items():
   h=int(hh);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in ds);walk(ch,(fs|set(ds))-{p}-fx.keys(),{**fx,p:h},r,p if h==1 else q)
 assert 10**55*7**11<10**65 and 10**62<10**65 and au((),73)<2
 for r in roots:walk(json.loads((P/f'OrdOwn65-{r}.json').read_text()),{r},{},r,0)
 print('small-s Euler handled, nodes/splits/newbase',ct,st,nm)
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 run()
