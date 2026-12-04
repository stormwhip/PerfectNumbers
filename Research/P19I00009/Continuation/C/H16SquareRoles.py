"""Three-receiver role restriction of the exact f18 h16 primary square."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1416 import AX
from Scope import init,prime,scope,S,SIG
from Multi import mixed

H=16
P=AX[H][0]
R=17569


def run():
    assert __debug__ and prime(P) and SIG(S,H)%P==0 and prime(R) and SIG(P,2)%R==0
    init()
    z=mixed(H,scope(H)|{P:2},(R,))
    assert z['scope']==[18,H,P,2]
    return z


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if a.check:assert out==json.loads((HERE/'H16SquareRolesReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
