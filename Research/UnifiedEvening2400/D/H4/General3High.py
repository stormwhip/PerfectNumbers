"""Universal bound for H<=2 in canonical root 3 via at most one extra ordinary and Euler; component 3 exponent unrestricted. Exact bitset exclusion plus post-filter paths."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));import PairScreen as p
from math import prod
from fractions import Fraction as Q
import gzip,hashlib

def run():
 # Add originally suppressed sources/targets 31,3229 if wanted; they were suppressed in the old 31 graph (safe to lose edges). 31 is forbidden here; 3229 can be ordinary or Euler so add own abundance / square-real cost.
 p.forbidden={7,11,13,19,31};p.fixed={3};p.SM=[x for x in p.small if x not in p.fixed|p.forbidden];p.U=sorted((set(p.graph)|p.sm)-p.fixed-p.forbidden);p.rs=[0]+p.U;p.qs=[0]+[x for x in p.U if x%4==1];p.iq={q:i for i,q in enumerate(p.qs)};p.allq=(1<<len(p.qs))-1
 p.qb={x:sum(1<<i for i,q in enumerate(p.qs) if i and (q+1)%x==0) for x in {*p.graph,*p.forbidden} if x<=max(p.qs)+1}
 p.W={x:p.certifyweight(Q(x*x+x+1,x*x)) for x in p.SM};p.WH={z:p.certifyweight(Q(z,z-1)) for z in p.U};p.WH[0]=p.W0;p.qextras=[]
 for i,q in enumerate(p.qs):p.add(p.qextras,1<<i,p.WH[q]-p.W.get(q,0))
 n=0
 while (p.T+1)**(2*(n+1))<=10**2400:n+=1
 const=Q(3,2)*Q(p.T+1,p.T)**n;lo=0;hi=p.M
 while lo+1<hi:
  m=(lo+hi)//2
  if const*p.pwupper(m)<2:lo=m
  else:hi=m
 p.cut=lo;assert const*p.pwupper(lo)<2
 nbytes=(len(p.qs)+7)//8;out=[];nm=0;generic=[];dest=p.outdir/'Root3H2.gz'
 # Acceptance must be read-only: compare every recomputed row with the
 # unpacked certificate, independent of gzip header/timestamp conventions.
 with gzip.open(dest,'rb') as z:
  for r in p.rs:
   m=p.solve(r);assert z.read(nbytes)==m.to_bytes(nbytes,'little');nm+=m.bit_count()
   while m:
    k=m&-m;m-=k;q=p.qs[k.bit_length()-1]
    if not r or not q:generic.append((r,q))
    if len(out)<80:out.append((r,q))
  assert not z.read(1), 'unexpected extra mask rows'
 print('root3 H2',len(p.rs),len(p.qs),'coarse pairs',nm,'gen',generic,'sample',out)
if __name__=='__main__':run()
