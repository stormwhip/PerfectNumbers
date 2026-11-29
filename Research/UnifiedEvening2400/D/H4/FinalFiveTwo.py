"""Exact remaining 5-high, 3^2, Euler=5 branch labels; analytical small-target closure modulo the high-exponent gcd sieve."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveTwoGraph import main as boundary,install29
from CompleteSquares import all_outputs
from Stripped import A,C,K,possible,X,B,Q,gcd,proven
from math import prod
J=lambda x:Q(x*x+x+1,x*x)
def run():
 boundarysets={b:[w for w,_ in ws] for b,ws in boundary()}; T=330000; F=all_outputs(T); named=set(F)|{p for ds in F.values() for p in ds};assert all(possible(p,0)==1 for p in named-{3,5,31,3229})
 big=0
 while X*(T+1)**(2*(big+1))<=B:big+=1
 fixed={3,5,31,3229};forbid={7,11,19};floor=Q(13,9)*Q(6,5)*Q(993,961)*Q(3230,3229)*J(13);head=Q(13,9)*Q(6,5)*Q(31,30)*Q(3229,3228)*Q(T+1,T)*J(T+1)**big; res={}
 for b,ws in boundarysets.items():
  aa=[]
  for w in ws:
   lower=floor*J(w)*(J(61) if b==61 else 1)
   if lower>2:continue
   ignore=fixed|forbid|{b,w}; agg={}; common=head*Q(b,b-1)*Q(w,w-1)
   for x,ds in F.items():
    if x%3!=2 or x in ignore or lower*J(x)>2:continue
    D=ds-{3,31,3229,b,w};
    if D&forbid:continue
    if not D:common*=J(x)
    elif len(D)==1:
     y=next(iter(D));agg[y]=agg.get(y,Q(1))*J(x)
   Ys=([13] if b==61 else (set(agg)|{p for p in F if p%3==1}|{0})-ignore)
   for y in Ys:
    if y:
     if y%3!=1 or y in ignore or (y!=13 and lower*J(y)>2):continue
     if y in F and F[y]-{3,31,3229,b,w}:continue
    val=common*(J(y) if y else J(T+1))*agg.get(y,1)
    if val>=2:aa.append((w,y,float(val)))
  res[b]=aa;print('final b',b,'(w,y) count',len(aa),'sample',aa[:80],flush=True)
 assert not res[13] and [(w,y) for w,y,_ in res[61]]==[(73,13)]
 return res
if __name__=='__main__':run()
