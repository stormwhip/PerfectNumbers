"""Follow only the exact h18 primary square on its compelled second prime."""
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

P=14863990260970928454597793518456513408240824053498335813959323819651
Q=277863066643770241
R=193503468182156146917145368022477
BASE=(3067,6277)
FULL=(3,7,19,R)


def run(priced=()):
    assert __debug__ and all(prime(p) for p in (P,Q,*BASE,*FULL)) and prod(FULL)==SIG(Q,2)
    assert SIG(S,18)%P==0 and SIG(P,2)%(Q*prod(BASE))==0
    heights,tail=axis(18,Q,((P,2),))
    assert heights==[1,2,4,5,6,8,9,10,12,13,14,16,17,18] and tail==37
    assert set(priced)<=set(heights)
    cuts=[]; left=[]
    for e in heights:
        hints=BASE+((R,) if e==2 else ())
        z=exact(18,((P,2),(Q,e)),hints)
        assert z['scope']==[18,18,P,2,Q,e]
        if not z['closed'] and e in priced:
            rows=scope(18)|{P:2,Q:e}
            m=mixed(18,rows,hints,receivers=(T,S,P if e==2 else Q))
            assert m['scope']==z['scope']
            z=dict(scope=z['scope'],two_target=z,three_target=m,closed=m['closed'])
        if not z['closed']:left.append(e)
        cuts.append(z)
    return dict(scope=[18,18,P,2],owner=str(Q),axis=heights,tail=tail,remaining=left,closed=not left,cuts=cuts)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('priced',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.priced) or (10,12))))
    if args.check:assert out==json.loads((HERE/'H18Receipt.json').read_bytes())
    print(json.dumps(out,indent=2))
