"""Two-target loss certified against coarser fixed degree tests for excess, without huge-power loop."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Priced import lift,maybe
from Emitter import *
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import prod,lcm
@cache
def joint(q):
    e=466;cap=285;a=19;b=10;os=lambda t:[o for o in range(3,t,2) if (t-1)%o==0]
    for x,y in product([1,*os(31)],[1,*os(q)]):assert sum(2 if o==3 else o-3 for o in set([x,y]) if o>1)<=lcm(x,y)-1 and all(o%t for o in (x,y) for t in (31,q))
    def ls(t,o,k):return [(1,[0]),*lift(t,o,k)] if (t-1)%o==0 else [(1,[0])]
    U=F(1)
    for o in sorted(set(os(31)+os(q))):
        h=2 if o==3 else o-3;g={}
        for v,bb in ls(q,o,cap):
            # inverses for t powers via geometric progress, m<... => no more than least residue
            iv=pow(31,-1,v);inv=1
            for u,aa in ls(31,o,e):
                m=u*v;topbits=(m.bit_length()*a+b*h-1)//(b*h);sbound=1<<topbits
                for x in aa:
                    if x>=sbound:continue
                    # residue positive, use CRT quotient bound instead of building z explicitly
                    for y in bb:
                        t=(y-x)*inv%v;z=x+u*t
                        if z<3 or not z%2 or z in (7,11,19,31,q) or z>=sbound:continue
                        if z**(b*h)>=m**a or not maybe(z):continue
                        g[z]=max(g.get(z,1),F(m**a,z**(b*h)))
                inv=inv*iv%v
        U*=prod(g.values())
    return -(-U.numerator//U.denominator)

def out(q):
    U=joint(q);last=[]
    for e in [456,466]:
        keep=[];assert ((31**(e+1)-1)//30)%q and q%31
        for a in range(1,286,4):
            S=(q**(a+1)-1)//(q-1);u=0
            while S%31==0:S//=31;u+=1
            if (31**e*q**a)**10*(31**(e-u)*q**a)**19<=B**10*U:keep.append(a)
        last.append(max(keep))
    print('q, U, bounds',q,U,last,flush=True);return last
if __name__=='__main__':assert __debug__;[out(int(v)) for v in sys.argv[1:]]
