"""Ordinary rows supply both fixed 31 and the now named Euler q (61,73) at uniform 19/10."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Priced import lift,maybe
from Emitter import *
from fractions import Fraction as F
from itertools import product
from math import lcm,prod
from functools import cache
@cache
def loss(q,e,a=19,b=10):
    os=lambda t:[o for o in range(3,t,2) if (t-1)%o==0]
    for x,y in product([1,*os(31)],[1,*os(q)]):
        total=sum(2 if o==3 else o-3 for o in set((x,y)) if o>1)
        assert total<=lcm(x,y)-1 and 31%(x or 1)>=0 and all(o%t for o in (x,y) for t in (31,q))
    def ls(t,o,k):return [(1,[0]),*lift(t,o,k)] if (t-1)%o==0 else [(1,[0])]
    acc=F(1)
    for o in sorted(set(os(31)+os(q))):
        # one budget PER distinct order, even when both rows align, not two buffers.
        h=2 if o==3 else o-3; g={};bs=ls(q,o,357)
        for u,aa in ls(31,o,e):
            for v,bb in bs:
                m=u*v;inv=pow(u,-1,v)
                for x,y in product(aa,bb):
                    z=x+u*((y-x)*inv%v)
                    if z<3 or not z%2 or z in (7,11,19,31,q) or (z.bit_length()-1)*h*b>=m.bit_length()*a:continue
                    if z**(b*h)>=m**a or z**h*31**456>B or not maybe(z):continue
                    g[z]=max(g.get(z,1),F(m**a,z**(h*b)))
        acc*=prod(g.values())
    return -(-acc.numerator//acc.denominator)
if __name__=='__main__':
    assert __debug__;q=int(sys.argv[1]);U=loss(q,466);print(q,'U',U,flush=True)
    for e in [456,466]:
        bad=[]
        for a in range(1,358,4):
            S=(q**(a+1)-1)//(q-1);u=0
            while S%31==0:S//=31;u+=1
            if (31**e*q**a)**10*(31**(e-u)*q**a)**19>B**10*U:bad.append(a)
        print(e,'last not excluded by source',max(set(range(1,358,4))-set(bad)),flush=True)
