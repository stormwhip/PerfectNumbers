"""Cold h30 A1 exact primary complement; only P2 and P4 remain."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,PMORE,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,1];p=B.P;r={**setup(),A:1};es=B.E.split(r,p)
    assert B.R.C.valuation(B.E.state(r)[2],p)==1 and es==list(range(2,47,2))
    nested={}
    for k in es[2:]:
        if k in (6,8):
            f=B.P6 if k==6 else B.P8;j=max(f);r1={**r,p:k};js=B.E.split(r1,j)
            assert prod(f)==B.R.C.sigma(p,k) and B.R.C.valuation(B.E.state(r1)[2],j)==1
            assert js==list(range(2,11 if k==6 else 13,2));nested[k]=js
            for t in js:emit(run(1,'TSAPJ',p=k,je=t),[*s,p,k,j,t])
        else:
            z=run(1,'TSAP',p=k)
            if k in (10,12):assert z['floor']=={10:2477,12:2596}[k]
            emit(z,[*s,p,k])
    return dict(scope=s,whole_closed=False,owner=p,spectrum=es,owner_remaining=[2,4],nested_spectra=nested,prior_required='Cut30A10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
