"""Cold h12 Q6: all K heights except K6, including exhaustive two nested splits."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,K,L,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    r={**setup(),A:6};s=[12,12,A,6]
    ks=B.E.split(r,K);assert ks==[1,2,4,5,6,8,9,10,12,13,14] and B.R.C.valuation(B.E.state(r)[2],K)==1
    for k in ks:
        if k==6:continue
        if k in L:
            l=L[k];r2={**r,K:k};ls=B.E.split(r2,l)
            assert ls==([2,4,6,8] if k==2 else [2]) and B.R.C.valuation(B.E.state(r2)[2],l)==1
            for a in ls:
                keys={2:{2:'TSA',4:'TSAL',6:'TSL',8:'TSL'},4:{2:'TSA'}}[k][a]
                z=run(6,keys,ke=k,le=a)
                if (k,a)==(2,2):assert z['floor']==2685 and z['pairs']==[0,0]
                emit(z,[*s,K,k,l,a])
        else:emit(run(6,'TSK',ke=k),[*s,K,k])
    return dict(scope=s,whole_closed=False,remaining=[4,6],sextic_owner=K,sextic_spectrum=ks,sextic_remaining=[6],
                nested_owners=L,prior_required='Close12Q2.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
