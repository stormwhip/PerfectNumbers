"""Nodewise conserved-colour premium of ordered forest. Uses the same allocated column shares as Lead/Color."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from OrderCheck import *

def calc(k,w,detail=False,pattern='Ordnet160'):
 a=k-w;c=2*k+w;L=[];labels=set()
 @cache
 def row(p,h):
  j=v(sigma(p,h));neg=p%3==2
  if p%3==1 and h%3==2:return None # 3 would divide sigma
  b=v(p*p+p+1) if p%7 in (2,4) else 0;G=(p*p+p+1)//7**b if neg and b and h%3==2 else 1
  return F(p**((k if neg else a)*h)*G**w,7**(c*j))
 @cache
 def lower(p,H):
  neg=p%3==2;kk=k if neg else a;b=v(p*p+p+1) if p%7 in (2,4) else 0
  best=None;h=H
  while True:
   z=row(p,h)
   if z is not None:best=z if best is None else min(z,best)
   h+=2
   # For zero supply j=0; for ord1 or 3, j<=b+log7(h+1). Bound below independently of actual congruence.
   # R(h)=p^(kk*h)/(h+1)^c is monotone increasing from here, by one even step.
   if best is not None and p**(2*kk)*(h+1)**c>=(h+3)**c and F(p**(kk*h),7**(c*b)*(h+1)**c)>=best:return best
 def walk(t,fs,fx,r):
  vals=[row(p,h) for p,h in fx.items()];bs=fs|fx.keys();labels.update(bs)
  if any(x is None for x in vals) or 3 in bs or 19 in bs or any(p<r for p in bs):return F(B**k)
  base=prod(vals)*prod(lower(p,2) for p in fs)
  if t is True:
   I=lambda p,h:F(sigma(p,h),p**h);ab=I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)
   return F(B**k) if ab>2 or (not fs and au(tuple(sorted(fx.items())),r)<2) else base
  p=t['p'];H=t['stop'];assert p in fs and H>=2 and H%2==0 and set(map(int,t['row']))==set(range(2,H,2));low=base/lower(p,2)*lower(p,H)
  for hh,(ds,ch) in t['row'].items():
   h=int(hh);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in ds);res=walk(ch,(fs|set(ds))-{p}-fx.keys(),{**fx,p:h},r);low=min(low,res)
  return low
 for r in roots:L.append(walk(json.loads((P/f'{pattern}-{r}.json').read_text()),{r},{},r))
 assert max(v(p+1) for p in labels if p%4==1)<241 and max(v(p*p+p+1) for p in labels)<=6
 if detail:return dict(zip(roots,L))
 U=min(L);f=0
 while U>=10**(f+1):f+=1
 print('k/w',k,w,'external coloured premium >10^',f,'min root',roots[L.index(U)],flush=True);return U
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 run(160);budget=int(sys.argv[1]) if len(sys.argv)>1 else 360
 assert calc(8,7,pattern=f'Color{budget}')>10**budget
