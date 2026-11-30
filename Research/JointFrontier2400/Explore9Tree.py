"""Build a finite certificate on twelve remaining exterior candidates."""
from fractions import Fraction as F
from functools import cache
from sympy import factorint,isprime
from math import prod
from pathlib import Path
import json
from LeadSeven import A,sigma,v7
P=Path(__file__).resolve().parent
@cache
def children(p,f):
 n=sigma(p,f);return sorted(int(z) for z in factorint(n,limit=20000) if z not in (2,7) and A%z and isprime(z))
def row(p,f):return F(p**f,7**(2*v7(sigma(p,f))))
def cheap(p):return F(p**2,7**(2*(v7(p*p+p+1) if p%7 in (2,4) else 0)))
def tail(p,f):return cheap(p)*F(p**(f-2),(f+1)**2)
# For every h>=f, LTE deducts at most 7^{v7(h+1)} beyond the basic d.
def tree(q,fs,fixed,prem,depth):
 base=prem*prod(map(cheap,fs));
 if base>1:return True
 if depth==0:return False
 for p in sorted(fs,reverse=True)[:5]:
  branch={}; rest=base/cheap(p);f=2
  while rest*tail(p,f)<=1:
   ratio=rest*row(p,f)
   if ratio>1:branch[f]=True
   else:
    ch=children(p,f)
    if 19 in ch or (3 in set(ch)|fs|fixed|{q} and 5 in set(ch)|fs|fixed|{q}):branch[f]={'factors':ch,'direct':True}
    else:
     nf=(set(ch)|fs)-fixed-{q,p};t=tree(q,nf,fixed|{p},prem*row(p,f),depth-1)
     if t is False:break
     branch[f]={'factors':ch,'tree':t}
   f+=2
  else:return {'split':p,'stop':f,'rows':branch}
 return False
if __name__=='__main__':
 pack={}
 for q in [13,17,53,61,73,97,109,137,157,173,181,197]:
  fs=set(children(q,9))-{q};assert 19 not in fs;T=tree(q,fs,set(),F(q**9,10**55*7**(2*v7(sigma(q,9)))),4);print(q,bool(T),flush=True);pack[q]={'factors':sorted(fs),'tree':T}
 (P/'Seven9Tree.json').write_text(json.dumps(pack,indent=2)+'\n')
