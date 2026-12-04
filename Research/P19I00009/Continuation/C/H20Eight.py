"""Exact two-/three-receiver role census for the h20 primary eighth power."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H20High import H,P
from Multi import mixed
from Scope import S,T,SIG,init,prime,scope

HINTS=(1052413,151237)


def run():
    assert __debug__ and prime(P) and SIG(S,H)%P==0
    assert all(prime(r) and SIG(P,8)%r==0 for r in HINTS)
    init()
    rows=scope(H)|{P:8}
    out=mixed(H,rows,HINTS)
    assert out['scope']==[18,H,P,8] and out['closed']
    return out


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H20EightReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
