"""Cold h30 A12 primary high complement with no use of its composite residual."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,12];p=B.P;r={**setup(),A:12};es=B.E.split(r,p)
    assert B.R.C.valuation(B.E.state(r)[2],p)==1 and es==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32]
    for h in es[6:]:
        z=run(12,'TSP' if h%2==0 else 'TSAP',p=h)
        if h==10:assert z['floor']==2523 and z['pairs']==[64223,0,0] and z['qcuts']==9
        if h==14:assert z['floor']==2592 and z['pairs']==[258226,0,0,0,0] and z['qcuts']==18
        emit(z,[*s,p,h])
    return dict(scope=s,whole_closed=False,owner=p,spectrum=es,owner_remaining=es[:6],prior_required='Close30A6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
