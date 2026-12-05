"""Exterior linear-Euler budgets with true forbidden outputs and exact named-price checks."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2Extension import *
from Close22 import Roles,cost,accepts,C
from fractions import Fraction
from math import prod,gcd

def strong(w,t,h,k):
 X,o,D=T.E.state(w);ts=tuple(sorted((q for q in w if q>3000 and T.R.C.valuation(o,q)<w[q]),key=lambda q:q**(w[q]-T.R.C.valuation(o,q)),reverse=True)[:k]);ns=Roles.known(w,D,h);B=10**2400;Roles.V.cost=cost;Roles.V.fermat=accepts
 res=cost(w,ts,ns,details=True)
 if res is None:return None
 raw,worst,regular,_,gaps=res
 if any(e%2 for e in w.values()):return dict(scope=t,closed=True,why='fixed_euler',targets=ts) if raw>B else None
 if raw<=B*worst:return None
 v=C.output(w,ts,ns);assert v['raw']==raw and not v['interior'] or v['raw']==raw
 if v['interior']:return None
 mus={};valid={};base=X*D*prod(v['odds'])
 for q in ns:
  c=T.R.C.valuation(D,q);vals=[]
  for e in range(c+c%2,(B//X).bit_length()+1,2):
   up=q**(e-c)
   if X*D*up>B:break
   sig=T.R.C.sigma(q,e)
   if gcd(sig,35)>1 or any(T.R.C.valuation(sig,p)+T.R.C.valuation(o,p)>z for p,z in w.items()):continue
   rr=tuple(T.R.C.valuation(sig,p) for p in ts);vals.append((up,sig,rr,q**e,prod(p**g for p,g in zip(ts,rr))**2))
  if not vals:return None
  mus[q]=vals[0][0];valid[q]=vals
 F=base*prod(mus.values());assert F%v['F0']==0;cap=B//F
 ext=[(ids,M,q0,min(hi,cap)) for ids,M,q0,hi in v['coords'] if q0<=cap];caps=[B//(F//(Z*f)) for (_,_,Z),f in zip(v['blocks'],v['odds'])]
 for p in ns:
  for up,sig,rr,cc,h2 in valid[p]:
   affordable=min(B//(F//mus[p]*up),sig)
   for ids,M,q0,hi in ext:
    if q0<=affordable and all(a+b<=g for a,b,g in zip(ids,rr,gaps)) and raw*q0*cc<=B*M*M*regular[p]*h2:return None
 v.update(coords=ext,caps=caps,qcap=cap,F0=F,named_open=[]);env,pairs,free,_,_=C.project(v)
 if free:return None
 cert=[C.carrier(v,j,en,budget=200000,early=True) for j,en in enumerate(env) if en]
 if all(z['complete'] and not z['open'] and not z['remaining'] for z in cert):return dict(scope=t,closed=True,why='ban-aware exterior mass',targets=ts,F_floor=len(str(F))-1,pairs=pairs,crt=[z['stats'].get('crt',0) for z in cert]);return None

def run(e,hs,k):
 install();r,a,h,g=T.state();assert e in a['open'];r[T.P]=e;t=T.S+[T.P,e];path=(e,);q=max(q for d,qs in g.items() if (e+1)%d==0 for q in qs)
 for j in hs:
  d=T.exact_split(r,q,T.E.split(r,q));assert j in d['spectrum'];r[q]=j;t.extend((q,j));path+=j,;q=T.PATH.get(path)
 return strong(r,t,h,k)
if __name__=='__main__':k,e,*hs=map(int,sys.argv[1:]);print(json.dumps(run(e,hs,k)),flush=True)
