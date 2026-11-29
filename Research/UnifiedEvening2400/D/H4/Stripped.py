"""Potential modular supply for a fixed exponent pool and named high/Euler bases."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from Verify import *
from functools import lru_cache
import gzip
A=(31**269-1)//30//3229;C=(3229**103-1)//3228;K=X*A*C
U=sorted((set(graph)|sm)-fixed-forbidden);QTABLE=[0]+[x for x in U if x%4==1];RTABLE=[0]+U
assert gcd(A,C*3*X)==1 and gcd(C,3*X)==1 and A%3==2
@lru_cache(None)
def possible(z,ell):
 # All possible Euler or high exponents are covered; compute outputs using division-free recurrences modulo A.
 # A base dividing AC must be accounted separately in the budget.
 k=K if gcd(z,A*C)==1 else X
 v=z**(1 if ell else 4);n=1 if ell else 4;step=4 if ell else 2;s=z**step
 # Use exact complete products modulo A via geometric progression recurrence even for bases sharing z-1 with A.
 s0=(v*z-1)//(z-1)%A;coef=(s-1)//(z-1)%A;allpro=1
 while k*v<=B:
  allpro=(allpro*s0)%A;n+=step;v*=s;s0=(s*s0+coef)%A
 return gcd(A,allpro*z)
def main():
 assert possible(3,0)==1
 rr={r:possible(r,0) for r in U};qq={q:possible(q,1) for q in QTABLE if q}
 assert set(rr.values())==set(qq.values())=={1}
 print('all explicit sigma/base gcds = 1:',len(rr),len(qq),'Cartesian product',len(rr)*len(qq),'ordered distinct',len(rr)*len(qq)-len(qq));return rr,qq
if __name__=='__main__': main()
