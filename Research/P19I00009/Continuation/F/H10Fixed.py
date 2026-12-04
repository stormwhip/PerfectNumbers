"""Fixed Euler pricing for h10 P1 and its companions."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,C,Q,F,G1,G2,E,R
from H22 import abundant,I
from Roles import known,screen,T,S,V
from H54Tight import accepts,cost
from PrimeFilter import primes


def fixed(w,h,extra):
    X,o,D=E.state(w);a,n=abundant(w,h)
    if a>2:return dict(closed=True,why='abundance')
    ns=tuple(q for q in n if not E.split(w,q))
    if ns:return dict(closed=True,why='mandatory',empty=ns)
    ban=tuple(q for q in primes(700) if q>2 and q not in n and q not in w and a*I(q,2)>2)
    t=tuple(q for q in (T,S,*extra) if q in w and R.C.valuation(o,q)<w[q]);assert len(t)>=2
    f,k,rr=V.fermat,V.cost,V.ratio
    def ratio(q,e,tt,g,r,z):
        if q in ban or any(R.C.sigma(q,e)%p==0 for p in ban):return None
        return rr(q,e,tt,g,r,z)
    V.fermat,V.cost,V.ratio=lambda q:q not in ban and accepts(q),cost,ratio
    try:return dict(bans=ban,**screen(w,t,n,layer='first'))
    finally:V.fermat,V.cost,V.ratio=f,k,rr

if __name__=='__main__':
    p,a,x,b,y,c=setup();h=(*F,*G1,*G2);print(json.dumps(b),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in b['spectrum'];q=fixed({**x,C:e},h,(P,C));print(json.dumps(dict(scope=[12,10,P,1,C,e],**q)),flush=True)
