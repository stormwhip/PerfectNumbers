"""Cold final complement of h30 A4, after its exact Part30A4 proof."""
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
    z=run(4,'TSQ',qe=4);assert z['floor']==2782 and z['pairs']==[0,0] and z['qcuts']==3
    emit(z,[*s,q,4])
    k=max(QF[4,1]);r[q]=1;ks=B.E.split(r,k)
    assert B.R.C.valuation(B.E.state(r)[2],k)==1 and ks==list(range(2,31,2))
    for h in ks[1:]:emit(run(4,'TSAQK',qe=1,ke=h),[*s,q,1,k,h])
    l=max(KF[4,1,2]);r[k]=2;ls=B.E.split(r,l)
    assert B.R.C.valuation(B.E.state(r)[2],l)==1 and ls==list(range(2,41,2))
    for h in ls:
        z=run(4,'TSQL',qe=1,ke=2,le=h)
        if h==6:assert z['floor']==2458
        emit(z,[*s,q,1,k,2,l,h])
    return dict(scope=s,closed=True,whole_closed=False,owner=q,owner_remaining=[],nested_spectra={str(k):ks,str(l):ls},remaining=[1,2,6,12],prior_required='Part30A4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
