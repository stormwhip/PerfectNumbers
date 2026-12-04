"""Follow h22 exact primary square along a second compulsory axis."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Axis import axis,exact
from Multi import mixed
from Scope import S,T,SIG,prime,scope

P=345187481138292622844800886903949717095755146452651593639933
Q=3486723252108824265000136441
FULL=(3,31,14719207,8881117059883696424333079044238275015950836673)
DATA={2:(14719207,FULL[-1]),4:(5,11,281),10:(199,)}


def run(priced=(2,6,8)):
    assert __debug__ and all(prime(p) for p in (P,Q,*FULL)) and prod(FULL)==SIG(Q,2)
    assert SIG(S,22)%(P*Q)==0
    heights,tail=axis(22,Q,((P,2),))
    assert heights==[1,2,4,5,6,8,9,10] and tail==23 and set(priced)<=set(heights)
    cuts=[]; left=[]
    for e in heights:
        hints=DATA.get(e,())
        assert all(prime(q) and SIG(Q,e)%q==0 for q in hints)
        z=exact(22,((P,2),(Q,e)),hints)
        assert z['scope']==[18,22,P,2,Q,e]
        if not z['closed'] and e in priced:
            rows=scope(22)|{P:2,Q:e}
            m=mixed(22,rows,hints,receivers=(T,S,P if e==2 else Q))
            assert m['scope']==z['scope']
            z=dict(scope=z['scope'],two_target=z,three_target=m,closed=m['closed'])
        if not z['closed']:left.append(e)
        cuts.append(z)
    return dict(scope=[18,22,P,2],owner=str(Q),axis=heights,tail=tail,remaining=left,
                closed=not left,cuts=cuts)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H22Receipt.json').read_bytes())
    print(json.dumps(out,indent=2))
