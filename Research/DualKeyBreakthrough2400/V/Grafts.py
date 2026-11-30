"""Replay local and support-split certificates; repeat each forest with an independent simultaneous-cost kernel (handles optional present roots)."""
from pathlib import Path
import sys,json
from math import gcd,prod
from functools import cache
v=Path(__file__).resolve().parent;A=v.parent/'A';sys.path.insert(0,str(A));import Split as S
B=S.B
# Optional acceleration only; standard-library math is the default.
if '--gmp' in sys.argv:
 sys.path.insert(0,str(A/'scratch/dep'));from gmpy2 import mpz,gcd
else:mpz=int

def double(st,r,edges,head):
 kids={p:[] for p in set(r)|{q for q,p in edges}}
 for q,p in edges:kids[p].append(q)
 U=mpz(st.X*st.D*prod(r)*prod(q for q,p in edges));ban=mpz(prod(st.bad))
 def combine(ds):
  a=b=1
  for c,d in ds:a,b=a*c,min(a*d,b*c)
  return a,b
 @cache
 def price(p,k):
  best=[B+1,B+1]
  for odd,step in [(False,2),(True,4)]:
   if odd and (st.fixed_euler or p%4!=1 or gcd(p+1,ban)>1):continue
   e=k+(odd-k)%step;ct=0
   while ct<head and p**e<(best[1] if odd else max(best)):
    z=(p**(e+1)-1)//(p-1)
    if gcd(z,ban)==1:
     ct+=1;y=z//(1+odd);w=y
     while (g:=gcd(w,U))>1:w//=g
     a,b=combine(price(q,S.val(y,q)) for q in kids[p] if y%q==0);w*=p**e
     if not odd:best[0]=min(best[0],a*w)
     best[1]=min(best[1],(a if odd else b)*w)
    e+=step
   best[1]=min(best[1],p**e)
   if not odd:best[0]=min(best[0],p**e)
  return tuple(best)
 vals=[S.val(st.D,p) for p in r];c,d=combine(price(p,max(1,k)) for p,k in zip(r,vals));return st.X*(st.D//prod(p**k for p,k in zip(r,vals)))*(c if st.fixed_euler else d)
class Cross:
 def __init__(self,s,r,e,h):self.value=double(s,r,e,h)
 def lower(self):return self.value,None
if __name__=='__main__':
 ix=json.loads((A/'Boost2.json').read_bytes());keys=set(ix['batch']['excluded']);base=json.loads((A/'BoostRows.json').read_bytes());dom={k+','+str(j) for k,row in base.items() for j in row['remain']};assert keys<=dom;S.A.C.Forest=Cross
 for kind in ['locals','splits']:
  for name in ix.get(kind,[]):
   p=json.loads((A/name).read_bytes());ec=S.A.Recheck(p['ecpp'],{});known=set(p['primes']);assert all(ec.prime(t) for t in known);ks=set(p['rows']);assert ks<=dom and not ks&keys;keys.update(ks)
   if kind=='splits':S.replay(name)
   else:
    for k,o in p['rows'].items():assert S.check(k,o,ec,known)>=2400
   print('cross-checked local grafts',name,len(ks),flush=True)
 left=dom-keys;print('remaining',len(left),'by first',[sum(k.startswith(str(f)+',') for k in left) for f in (1,16,22)])
