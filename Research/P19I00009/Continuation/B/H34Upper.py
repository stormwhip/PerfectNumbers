"""Exact spectral split and closed upper heights of a certified h34 forced owner."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Scope import registry,E,O,R,seed,BASE
from Low70 import prepare
from Roles import known,T,S
from TightBank import cost
from PrimeFilter import accepts
import Carrier as C

Q=47557663268549720622729950617588927851162140359198567492487184101576874718279807231831
FAC=(29,41,661,139343,387764891790389,11659904839235778091,Q)


def setup():
    prepare(2);old=O.owner_registry();g=registry((HERE/'H34LargePrime.json',));O.owner_registry=lambda:lambda p:g(p) or old(p)
    r=seed(34);_,_,d=E.state(r)
    assert R.C.sigma(S,34)%prod(FAC)==0 and all(O.owner_registry()(p) for p in (*FAC,*BASE))
    assert R.C.valuation(d,Q)==1 and Q%4==3 and E.split(r,Q)==[2,4,6]
    return r


def run():
    assert __debug__
    r=setup();a,b=C.V.cost,C.V.fermat;C.V.cost=cost;C.V.fermat=accepts;states=[]
    try:
        for h,m,w in [(4,2846,2831),(6,3364,3349)]:
            s=r|{Q:h};_,o,d=E.state(s);ts=(T,S,Q)
            assert all(s[p]>R.C.valuation(o,p) for p in ts)
            n=known(s,d,(*FAC,*BASE));raw,worst,*_=cost(s,ts,n,details=True)
            assert raw>R.B*worst and [len(str(int(x)))-1 for x in (raw,raw/worst)]==[m,w]
            z=C.output(s,ts,n);env,pairs,free,_,cuts=C.project(z)
            assert not any(pairs) and not(free or z['interior'] or z['named_open'] or cuts)
            assert all(not x for x in env)
            states.append(dict(scope=[12,34,Q,h],raw_floor=m,nonlinear_floor=w,closed=True))
    finally:C.V.cost,C.V.fermat=a,b
    return dict(scope=[12,34],owner=Q,initial=[2,4,6],closed_heights=[4,6],remaining=[2],states=states,whole_closed=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
