"""Recompute strict h48 primary cuts under the original fixed seed."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H48Scout import check,prep70,E,O,R,S,P,seed,part

PAIR={25:2441,29:2553,33:2524,37:2557,38:2620,40:2573}
THREE={9:2440,13:2575,17:2760,20:2854,21:2852,22:2859,24:2945,26:3046,28:3074,30:3142,32:3267,34:3321,36:3357}
SHORT=(29,139343,3084274019,387764891790389)


def run():
    assert __debug__
    prep70(2); r=seed(48); X,Y,D=E.state(r)
    assert R.C.sigma(S,48)==part(S,7)*part(S,49) and prod(SHORT)==part(S,7)
    assert all(O.owner_registry()(q) for q in SHORT) and all(D%q==0 for q in SHORT)
    assert O.owner_registry()(P) and D%P==0
    c=R.C.valuation(D,P); e=c
    while X*(D//P**c)*P**e<=R.B:e+=1
    axis=E.split(r,P); assert len(axis)==30
    assert not set(PAIR)&set(THREE) and set(PAIR)|set(THREE)<=set(axis)
    for mode,cuts in (('pair',PAIR),('primary',THREE)):
        for a,s in cuts.items():
            v=check(a,target=mode)
            assert v['scope']==[12,48,P,a] and v['closed'] and v['floor']==s
            print(json.dumps(v,sort_keys=True),flush=True)
    gone=sorted(set(PAIR)|set(THREE)); left=sorted(set(axis)-set(gone)); assert left==[1,2,4,5,6,8,10,12,14,16,18]
    return dict(scope=[12,48],owner=P,axis=axis,tail=e,closed_heights=gone,remaining=left,whole_closed=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__); p.add_argument('--check',action='store_true',required=True); p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
