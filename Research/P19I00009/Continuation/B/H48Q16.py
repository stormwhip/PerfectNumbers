"""Replay the exact h48 primary-square / secondary-16 branch via its compulsory ECPP prime."""
from argparse import ArgumentParser
from math import prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H48ExtraOwner as A

Q=40043070799
P=565312692200297555072604620826246682589966436759858768176076218597620330576111164513925309955015727628002899063395062066016979732127584052185943409127425919
F=(307,251774004997,P)


def run():
    assert __debug__
    r,q,axis=A.initial(2);assert q==Q and 16 in axis
    r[q]=16;assert A.R.C.sigma(q,16)==prod(F)
    old=A.O.owner_registry;g=A.registry((A.HERE/'H48Q16Prime.json',));base=old();A.O.owner_registry=lambda:lambda p:g(p) or base(p)
    try:
        assert all(A.O.owner_registry()(p) for p in F) and A.R.C.valuation(A.E.state(r)[2],P)==1
        a=A.E.split(r,P);assert a==[2]
        x,_,d=A.E.state(r);tail=2
        while x*(d//P)*P**tail<=A.R.B:tail+=1
        assert all(A.E.state(r|{P:k}) is None for k in range(1,tail) if k!=2)
        get=A.get;A.get=lambda e:(r.copy(),Q,P,a,F) if e==16 else get(e)
        try:z=A.check(16,2,'own')
        finally:A.get=get
        scope=[12,48,A.P,2,Q,16];assert z['scope']==scope+[P,2] and z['closed'],z
        return dict(scope=scope,axis=a,owner=P,closure=z,remaining=[],closed=True)
    finally:A.O.owner_registry=old

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
