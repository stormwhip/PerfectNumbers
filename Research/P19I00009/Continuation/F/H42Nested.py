"""h42 low primary leaves: exact verified mandatory secondary spectra."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Low import P,BASE,EXTRA
from H42 import E,O,R,FACT,check as setup,evaluate,seed,registry
from Roles import known

Q4=266659718257548373338995789039481951012548591
SRC={1:3922790083,2:58777774029199,4:Q4,9:3922790083}
SIG={3922790083:(3,7,509293,1438808966941),58777774029199:(3,19,127,139,439,679219,11514856938241),16427:(19,853,16651)}


def run():
    setup();r=registry((Path(__file__).with_name('H42Primes.json'),));O.owner_registry=lambda:r
    assert all(r(q) for fs in SIG.values() for q in fs)
    assert r(5) and r(51551) and r(Q4) and 5*51551*Q4==R.C.sigma(P,4)
    assert all(prod(fs)==R.C.sigma(p,2) for p,fs in SIG.items())
    par=seed(42);out={}
    for e,q in SRC.items():
        rows={**par,P:e};X,a,D=E.state(rows);assert r(q) and D%q==0
        s=E.split(rows,q);out[e]=dict(owner=q,spectrum=s)
    return out

if __name__=='__main__':
    z=run();print(json.dumps(z),flush=True)
    if sys.argv[1:]:
        e,*hs=map(int,sys.argv[1:]);q=SRC[e]
        par={**seed(42),P:e};hints=(*FACT,*EXTRA,51551,Q4,*(p for fs in (*BASE.values(),*SIG.values()) for p in fs))
        for h in hs:
            assert h in z[e]['spectrum']
            rr={**par,q:h};X,a,D=E.state(rr)
            if any(k%2 for k in rr.values()):
                from fractions import Fraction
                from H54Tight import cost,accepts
                from Roles import T,S,V,screen
                ns=known(rr,D,hints);A=Fraction(a,X)
                for p in ns:
                    v=R.C.valuation(D,p);i=v+v%2
                    A*=Fraction(R.C.sigma(p,i),p**i)
                if A>2:
                    print(json.dumps(dict(scope=[12,42,P,e,q,h],why='abundance',closed=True)),flush=True);continue
                old,flt=V.cost,V.fermat;V.cost,V.fermat=cost,accepts
                try:w=screen(rr,tuple(t for t in (T,S,P,q) if R.C.valuation(a,t)<rr[t]),ns,layer='first')
                finally:V.cost,V.fermat=old,flt
            else:
                try:w=evaluate(par,h,q,hints,(P,))
                except AssertionError:w=dict(closed=False,method='unresolved_guard')
            print(json.dumps(dict(scope=[12,42,P,e,q,h],**w)),flush=True)
