"""Check the complete exact compulsory owner axis in h48's secondary height 22."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H48ExtraOwner as A

V=1019460971
FAC=(47,252449,1700759,V)
EXTRA={2:(7,13,19,601099290000997),4:(5,21991),6:(211,),8:(7,13,19,601099290000997,397)}


def run():
    assert __debug__
    r,q,live=A.initial(2);assert 22 in live and q==40043070799;r[q]=22
    prime=A.O.owner_registry();assert A.R.C.sigma(q,22)%prod(FAC)==0 and all(prime(t) for t in FAC)
    assert A.R.C.valuation(A.E.state(r)[2],V)==1 and V%4==3
    axis=A.E.split(r,V);assert axis==list(range(2,27,2))
    s=[12,48,A.P,2,q,22];out=[];a,b=A.Roles.V.fermat,A.Roles.V.cost
    try:
        A.Roles.V.fermat,A.Roles.V.cost=A.accepts,A.cost
        for k in axis:
            t=r|{V:k};_,o,d=A.E.state(t);fs=EXTRA.get(k,());sv=A.R.C.sigma(V,k)
            assert sv%prod(fs)==0 and all(prime(p) for p in fs)
            if k==2:assert sv==prod(fs)
            n=A.known(t,d,(*A.SHORT,378869,*A.F[2],*FAC,*fs));ts=tuple(p for p in (A.T,A.S,A.P,q) if t[p]>A.R.C.valuation(o,p))
            z=A.screen(t,ts,n,layer='first');assert z['closed'],(k,z)
            out.append(dict(scope=s+[V,k],**z))
    finally:A.Roles.V.fermat,A.Roles.V.cost=a,b
    assert [t['floor'] for t in out[:4]]==[2972,2970,2988,3039]
    return dict(scope=s,owner=V,axis=axis,cases=out,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
