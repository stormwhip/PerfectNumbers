"""h16 P2/Q1 exact fixed Euler third owner partition."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H16Odd import ready,F1,P,Q,E,R
from Close64 import exact_split
from Roles import known,screen,T,S,V
from H54Tight import cost,accepts

C=F1[-1]


def setup():
    p,s,c,b,h=ready();assert 1 in b['spectrum'];r={**c,Q:1}
    z=exact_split(r,C,E.split(r,C));return r,h,z


def price(r,h,e):
    w={**r,C:e};x,o,d=E.state(w);n=known(w,d,h);t=tuple(p for p in (T,S,P,C) if R.C.valuation(o,p)<w[p]);f,k=V.fermat,V.cost;V.fermat,V.cost=accepts,cost
    try:return screen(w,t,n,layer='first')
    finally:V.fermat,V.cost=f,k

if __name__=='__main__':
    r,h,z=setup();print(json.dumps(z),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in z['spectrum'];print(json.dumps(dict(scope=[12,16,P,2,Q,1,C,e],**price(r,h,e))),flush=True)
