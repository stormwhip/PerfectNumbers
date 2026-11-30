"""Independent stdlib small-label abundance completion after naming the Euler."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Check import *

@cache
def reps():
 m=7;roots=(2,4);xs=set();far=0
 for j in range(1,907):
  assert all(x%m==x and (x*x+x+1)%m==0 for x in roots) and roots[0]!=roots[1]
  for r in roots:
   for k in range(10):
    p=r+k*m
    if p>1 and p%2 and p not in (7,19):
     if p>10**9:far+=1
     else:xs.add(p)
  roots=tuple(pow(r,7,7*m) for r in roots);m*=7
 return xs,far
@cache
def tail(L):
 xs,far=reps();return F(109,10**7)+F(far,10**9)+sum((F(1,p-1) for p in xs if p>L),F(0))

def run(q):
 fx={3:2,13:1} if q==13 else {3:2,13:2,61:2,97:1};B=10**55;n=ns=nxt=0;Ls=[]
 def w(t,fs,fix,lo):
  nonlocal n,ns,nxt
  n+=1;bs=fs|fix.keys();c=prod(price(p,h) for p,h in fix.items())*prod(bare(p) for p in fs);ab=F(sigma(7,906),7**906)*prod(F(sigma(p,fix.get(p,2)),p**fix.get(p,2)) for p in bs)
  if t is True:
   src=prod(sigma(p,h) for p,h in fix.items());assert c>B or 19 in bs or ab>2 or any(src%p**(h+1)==0 for p,h in fix.items());return
  if 'next' in t:
   nxt+=1;L=t['L'];Ls.append(L);assert not fs and 50<=L<10**7 and L>=lo
   k=0
   while c*100**(k+1)<=B:k+=1
   assert F(k,L)+tail(L)<1-ab/2
   opts=set(p for p in range(lo+1,L+1) if p not in bs|{7,19} and prime(p));assert opts==set(map(int,t['next']))
   for p in opts:assert A%p;w(t['next'][str(p)],{p},fix,p)
   return
  ns+=1;p=t['p'];H=t['stop'];assert p in fs and H>=2 and not H%2 and c*p**(H-2)>B*(H+1)**2 and set(map(int,t['row']))==set(range(2,H,2))
  for hh,(xs,ch) in t['row'].items():
   h=int(hh);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in xs);w(ch,(fs|set(xs))-{p}-fix.keys(),{**fix,p:h},lo)
 w(json.loads((P/f'small{q}.json').read_text()),set(),fx,2);print('small',q,'nodes/splits/abundance-pivots/max-cut',n,ns,nxt,max(Ls))
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 assert (10**7)**110>A
 run(13);run(97)
