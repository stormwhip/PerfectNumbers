"""Exact partial h12: cover five upper A heights and two upper D heights under A²."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,D,PS,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    high=(8,10,12,14,16)
    for a in high:
        z=run(a)
        if a==8:assert z['pairs']==[2932,0] and z['carriers'][0]['stats']['crt']==1844
        if a==16:assert z['why']=='reserve' and z['mass_floor']==2403
        emit(z,[12,12,A,a])
    r={**setup(),A:2};ds=B.E.split(r,D)
    assert B.R.C.valuation(B.E.state(r)[2],D)==1 and ds==[2,4,6,8]
    for d in (6,8):emit(run(2,'TSD',de=d),[12,12,A,2,D,d])
    return dict(scope=[12,12],whole_closed=False,owner=A,spectrum=PS,remaining=[2,4,6],
                secondary_owner=D,secondary_scope=[12,12,A,2],secondary_spectrum=ds,secondary_remaining=[2,4])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
