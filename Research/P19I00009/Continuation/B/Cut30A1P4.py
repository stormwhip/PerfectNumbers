"""Cold h30 A1/P4 nine exact J heights and full nested I split."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,JF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    p=B.P;s=[12,30,A,1,p,4];r={**setup(),A:1,p:4};j=max(B.F[4]);es=B.E.split(r,j)
    assert prod(B.F[4])==B.R.C.sigma(p,4) and B.R.C.valuation(B.E.state(r)[2],j)==1 and es==list(range(2,19,2))
    for h in es[1:]:
        z=run(1,'TSAPJ',p=4,je=h)
        if h==4:assert z['floor']==2555
        emit(z,[*s,j,h])
    i=max(JF[4,2]);r[j]=2;cs=B.E.split(r,i)
    assert B.R.C.valuation(B.E.state(r)[2],i)==1 and cs==list(range(2,27,2))
    for h in cs:
        z=run(1,'TSAPJI',p=4,je=2,ie=h)
        if h==4:assert z['floor']==2558
        emit(z,[*s,j,2,i,h])
    return dict(scope=s,closed=True,whole_closed=False,owner=j,spectrum=es,owner_remaining=[],nested_owner=i,nested_spectrum=cs,primary_remaining=[2],prior_required='Part30A1.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
