"""Check linear Euler forest(s) plus small-s aggregate guard using exact integers."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Check import A,P,prime,v,sigma,price,bare,F,prod,json

def four(S):
 assert 0<=S<=115
 X=7**906
 for s in range(S+1):
  for high in range(3):
   u=5+high*258+(2-high)*163;assert 906>s+u
   assert X*A*(2*7**s-1)*(10**7*7**254)**high*7**(2*(906-s-u))>10**2400*579125

def run(loc,S,smin=0,small=False):
 if loc=='out':four(S)
 tree=json.loads((P/('lin'+loc+str(S)+(f'from{smin}' if smin else '')+'.json')).read_text());n=sp=0
 def walk(t,fs,fix,q):
  nonlocal n,sp
  n+=1;opts={p for p in fs if not q and p%4==1 and smin<=v(p+1)<=S};bs=fs|fix.keys();c=prod(price(p,h) for p,h in fix.items())*prod(bare(p) for p in fs)
  # nc is the smallest among all possible owner positions, normalized by budget.
  nc=min([c/(10**62 if loc=='in' else 10**55*(7**S if not q else 1))]+[c/10**55/bare(p)*price(p,1) for p in opts]);
  if t is None:
   assert small and not fs and (fix=={3:2,13:1} or fix=={3:2,13:2,61:2,97:1});return
  if t is True:
   I=lambda p,h:F(sigma(p,h),p**h)
   abund=I(7,906)*prod(I(p,fix.get(p,2)) for p in bs)*min([F(1)]+[I(p,1)/I(p,2) for p in opts]);assert nc>1 or abund>2 or 19 in bs;return
  sp+=1;p=t['p'];stop=t['stop'];assert p in fs and stop%2==0 and stop>=2 and nc*p**(stop-2)>(stop+1)**2
  assert set(map(int,t['row']))==set(range(2,stop,2))|({1} if p in opts else set())
  for hstr,(ds,node) in t['row'].items():
   h=int(hstr);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in ds)
   walk(node,(fs|set(ds))-{p}-fix.keys(),{**fix,p:h},q or h==1)
 walk(tree,{3},{},loc=='in');print('linear',loc,S,'nodes/splits',n,sp)
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 run('in',0);run('out',0)
 for a in sys.argv[1:]:
  if a=='--small':
   from CheckSmall import run as smallrun
   run('out',32,small=True);smallrun(13);smallrun(97)
  else:run('out',*map(int,a.split(':')))
