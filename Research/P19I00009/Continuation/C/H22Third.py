"""Refine the h22 double-square leaf by its third compulsory prime."""
from argparse import ArgumentParser
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H22 import P,Q,FULL,DATA
from Axis import axis,exact
from Multi import mixed
from Scope import S,T,SIG,prime,scope

H=22
R=FULL[-1]


def run(priced=(2,)):
    assert __debug__ and all(prime(p) for p in (P,Q,*FULL)) and prod(FULL)==SIG(Q,2)
    assert SIG(S,H)%(P*Q)==0
    heights,tail=axis(H,R,((P,2),(Q,2)))
    assert heights==[1,2,4,5,6] and tail==13 and set(priced)<=set(heights)
    cuts=[]; left=[]
    for e in heights:
        more=((P,2),(Q,2),(R,e))
        a=exact(H,more,DATA[2])
        assert a['scope']==[18,H,P,2,Q,2,R,e]
        if not a['closed'] and e in priced:
            rows=scope(H)|dict(more)
            m=mixed(H,rows,DATA[2],receivers=(T,S,P))
            assert m['scope']==a['scope']
            a=dict(scope=a['scope'],two_target=a,three_target=m,closed=m['closed'])
        if not a['closed']:left.append(e)
        cuts.append(a)
    return dict(scope=[18,H,P,2,Q,2],owner=str(R),axis=heights,tail=tail,remaining=left,closed=not left,cuts=cuts)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('priced',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.priced) or (2,))))
    if args.check:assert out==json.loads((HERE/'H22ThirdReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
