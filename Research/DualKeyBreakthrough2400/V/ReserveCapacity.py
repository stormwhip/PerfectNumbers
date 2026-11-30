"""Reconstruct all AP windows from frozen order roots, partition among processes, exact deficit test. --gmp optional large integer acceleration. No candidate-code imports."""
import sys
from pathlib import Path
from functools import cache
from math import gcd,isqrt,prod
from multiprocessing import Pool
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v.parents[1]/'Conserved2400/D'));from Joint import lifts,p,s,A,C,vc
from Internal import rt
R=10**11+1
if '--gmp' in sys.argv:
 sys.path.insert(0,str(v.parent/'A/scratch/dep'));import gmpy2 as g
 ir=lambda n,e:g.iroot(n,e)[0];integer=g.mpz
else:ir=rt;integer=int

def task(args):
 f,st,end,stride=args;items=0;nwin=0
 @cache
 def bound(mod,E,G):
  # If r^E<mod^G then r < 2^ceil(G*bitlength(mod)/E); this cheap outward cap is often too large. Tighten via binary-near root of residual power.
  n,j=divmod(G,E);rem=1 if not j else ir(mod**j,E)+1;return mod**n*rem
 def test(m,u,h):
  nonlocal nwin,items
  if m==1:return
  for c in [1,2]:
   k=f*(2 if c==1 else 1);G=39*k;E=20*h*(k-1);d=gcd(E,G);E//=d;G//=d
   for l,Z in [(269,integer(A)),(103,integer(C))]:
    step=2*l*m;res=1+2*l*((u-1)*pow(2*l,-1,m)%m);lo=R+(res-R)%step
    if lo**c*R>Z or (lo.bit_length()-1)*E>=G*m.bit_length():continue
    hi=min((Z//R if c==1 else isqrt(Z//R)),bound(m,E,G))
    if lo>hi:continue
    # Choose side by actual number of residues; source of inequalities differs from author's outward cap checks only in ordering.
    kl=(Z+hi**c-1)//hi**c;km=Z//lo**c;kr=(Z*pow(res,-c,step))%step;kl=max(kl,R);kl+=(kr-kl)%step
    n=(hi-lo)//step+1;nk=max(0,(km-kl)//step+1);nwin+=1
    if nk<n:
     for j in range(int(kl),int(km)+1,step):
      if Z%j==0:
       a=ir(Z//j,c);assert j*a**c!=Z or a%step!=res or a<lo or a>hi
    else:
     for j in range(int(lo),int(hi)+1,step):assert Z%j**c
    items+=min(n,nk)
 ls=[(1,(0,))]+list(lifts(p,3,268));
 for i in range(st,min(len(ls),end),stride):
  t,aa=ls[i]
  for z,bb in vc:
   for a in aa:
    for b in bb:test(t*z,b+z*((a-b)*pow(z,-1,t)%t),2)
 if st==0:
  for t,o,n in [(p,5,268),(p,15,268),(s,269,101),(s,807,101)]:
   if R**(20*(o-3)*(f-1))>=t**(n*39*f):continue
   for m,rs in lifts(t,o,n):
    for r in rs:test(m,r,o-3)
 assert all(3**(20*(t-1)*(f-1))>=t**(39*f) for t in (p,s));return nwin,items
if __name__=='__main__':
 assert __debug__;f=int(sys.argv[1]);n=int(sys.argv[2]);
 with Pool(n) as pool:o=pool.map(task,[(f,i,269,n) for i in range(n)])
 print('no deficit; denominator',f,'windows/',sum(x for x,y in o),'integer divisions',sum(y for x,y in o))
