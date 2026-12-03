"""Derive 520 supplier intervals directly with separate same-block r and opposite-block t; no global roughness mutation."""
import sys,json
from pathlib import Path
from functools import cache
from math import gcd
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Reserve7 import root,A,C
L=H.parents[1]/'ExactPricing2400/LinearPilot';B=10**2400;X=31**268*3229**102;paid=X*A*C;Q=10**520;K=10**180
@cache
def phi(d):return sum(gcd(j,d)==1 for j in range(1,d+1))

def envelope(ell,Z,r,t):
 bins={};h=2
 def add(c,a,u):
  if u>=r:bins[c,a]=max(bins.get((c,a),0),u)
 while X*Q*r**h<=B:
  for d in range(3,h+2,2):
   if (h+1)%d:continue
   x=max(r,root(Q-1,phi(d)));c=1
   while c<=h and x**c*r<=Z:
    v=x**(h-c);U=Z//x**c
    if c%2 and U>=r*r and paid*Q*K*t*v<=B:add(c,2,root(U,2))
    if paid*Q*K*t*r*v<=B:
     if h>=2*c:sf=U if paid*Q*K*t*Z*x**(h-2*c)<=B else 0
     else:
      n=-(-paid*Q*K*t*Z//B);rp=root(n,2*c-h);rp+=rp**(2*c-h)<n;sf=Z//max(x,rp)**c
     if U<r**3:add(c,1,sf)
     elif U<r**4 and c%2==0:add(c,1,sf);add(c,3,root(U,3));add(2,1,U//r**2)
     else:add(c,1,U)
    c+=1
  h+=2
 return {(ell,c,a):(r,u) for (c,a),u in bins.items()}

def run():
 data=json.loads((L/'Scope180Q520.json').read_bytes());prior=json.loads((L/'Budget170Q525.json').read_bytes());old={tuple(r['key']):tuple(r['interval']) for r in prior['parts']};bins=envelope(103,C,5*10**12,79*10**11);assert not bins;bins.update(envelope(269,A,79*10**11,5*10**12));stored={tuple(t['key']):tuple(t['span']) for t in data['parts']};# Stock uses floor(K*opposite/self), possibly one extra endpoint vs exact multiplication.
 assert bins.keys()==stored.keys() and all(stored[k][0]==a and stored[k][1]>=b for k,(a,b) in bins.items());gaps={}
 for t in data['parts']:
  k=tuple(t['key']);a,b=stored[k];x=min(b,old[k][1])+1 if k in old else a;assert not k in old or old[k][0]==a;want=[x,b] if x<=b else None;assert t['gap']==want
  if want:gaps[k]=want
 assert gaps=={tuple(t['key']):t['interval'] for t in data['tests']};m=361;units={pow(x,19,m) for x in range(m) if x%19};allowed=[y for y in range(1,m) if y%19 and A*pow(y,-2,m)%m in units];assert len(units)==18 and len(allowed)>0;print('PASS Q520 blocks',len(bins),len(gaps),'widened',sum(bins[k]!=stored[k] for k in bins),'mod361',len(allowed))
if __name__=='__main__':run()
