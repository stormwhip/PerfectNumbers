"""Independent additional cut on the h18 primary square's second axis."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18 import P,Q,R,BASE
from Axis import axis
from Multi import mixed
from Scope import S,T,SIG,prime,scope

H=18
HINTS={8:(1631143,71797339)}


def run():
    assert __debug__ and SIG(S,H)%P==0 and SIG(P,2)%Q==0 and all(prime(p) for p in (P,Q))
    hs,tail=axis(H,Q,((P,2),))
    assert 8 in hs and tail==37
    acc=[]
    for e,hints in HINTS.items():
        assert e in hs and all(prime(p) and SIG(Q,e)%p==0 for p in hints)
        rows=scope(H)|{P:2,Q:e}; z=mixed(H,rows,BASE+hints,receivers=(T,S,P))
        assert z['scope']==[18,H,P,2,Q,e] and z['closed']
        acc.append(z)
    return dict(scope=[18,H,P,2],owner=str(Q),exact_heights_excluded=sorted(HINTS),checks=acc)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H18FinerReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
