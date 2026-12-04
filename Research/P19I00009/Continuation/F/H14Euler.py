"""h14 fixed linear Euler at either mandatory root placement."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14 import setup,P,Q,F,G,E,O,R,registry,exact_split,test
from H22 import abundant,I
from Roles import known,screen,T,S,V
from H54Tight import cost,accepts
from PrimeFilter import primes

L=(2,41,47,237165948608116040601072102459407068883305646568877)
C=L[-1]

def setup_euler(e):
    p,s,_,_=setup();assert e in s['spectrum'] and e%6==2
    here=Path(__file__).resolve().parent;r=registry((here/'H14Primes.json',here/'H14EulerPrimes.json'));O.owner_registry=lambda:r
    assert all(r(p) for p in L) and prod(L)==Q+1 and R.C.sigma(P,e)%Q==0
    c={**p,P:e};b=exact_split(c,Q,E.split(c,Q));assert 1 in b['spectrum']
    w={**c,Q:1};z=exact_split(w,C,E.split(w,C));return c,b,w,z


def price(w):
    h2=(242059,1014973);h4=(241,881,3851,11520903221)
    assert all(O.owner_registry()(p) for p in (*h2,*h4)) and R.C.sigma(C,2)%prod(h2)==0 and R.C.sigma(C,4)%prod(h4)==0
    X,o,d=E.state(w);a,n=abundant(w,(*F,*G,*L,*h2,*h4))
    if a>2:return dict(why='abundance',closed=True)
    ban=tuple(q for q in primes(500) if q not in w and q not in n and q>2 and a*I(q,2)>2)
    t=tuple(p for p in (T,S,P,Q,C) if p in w and R.C.valuation(o,p)<w[p]);assert len(t)>=2
    f,k,rr=V.fermat,V.cost,V.ratio
    def ratio(q,e,tt,gg,zz,oo):
        if q in ban or any(R.C.sigma(q,e)%p==0 for p in ban):return None
        return rr(q,e,tt,gg,zz,oo)
    V.fermat,V.cost,V.ratio=lambda p:p not in ban and accepts(p),cost,ratio
    try:return dict(bans=ban,**screen(w,t,n,layer='first'))
    finally:V.fermat,V.cost,V.ratio=f,k,rr

if __name__=='__main__':
    e=int(sys.argv[1]);c,b,w,z=setup_euler(e);print(json.dumps(dict(secondary=b,tertiary=z)),flush=True)
    for h in map(int,sys.argv[2:]):
        assert not h or h in z['spectrum'];u={**w,C:h} if h else w
        print(json.dumps(dict(scope=[12,14,P,e,Q,1,*([C,h] if h else [])],**price(u))),flush=True)
