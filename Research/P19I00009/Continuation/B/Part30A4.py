"""Cold h30 A4: verified Q2 and high Q states, exact two-state complement."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,F,Q,QF,KF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,4];q=Q[4];r={**setup(),A:4};qs=B.E.split(r,q)
    assert prod(F[4])==B.R.C.sigma(A,4) and B.R.C.valuation(B.E.state(r)[2],q)==1 and qs==[1,2,4,5,6,8,9,10]
    for j in qs[3:]:emit(run(4,'TSQ',qe=j),[*s,q,j])
    k=max(QF[4,2]);r[q]=2;ks=B.E.split(r,k)
    assert B.R.C.valuation(B.E.state(r)[2],k)==1 and ks==[2,4,6,8,10]
    for h in ks[1:]:emit(run(4,'TSK',qe=2,ke=h),[*s,q,2,k,h])
    l=max(KF[4,2,2]);r[k]=2;ls=B.E.split(r,l)
    assert B.R.C.valuation(B.E.state(r)[2],l)==1 and ls==list(range(2,15,2))
    for h in ls:
        z=run(4,'TSL',qe=2,ke=2,le=h)
        if h==2:
            assert z['floor']==2550 and z['pairs']==[20207,802] and z['qcuts']==2
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[3156,164]
        emit(z,[*s,q,2,k,2,l,h])
    return dict(scope=s,whole_closed=False,owner=q,spectrum=qs,owner_remaining=[1,4],nested_spectra={str(k):ks,str(l):ls},prior_required='Cut30A8.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
