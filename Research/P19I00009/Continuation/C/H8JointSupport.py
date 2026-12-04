"""Exact h8 P^8 exclusion using two proved absences and joint role pricing."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H8Low import H,P8,init,scope,source
from Multi import mixed


def run():
    assert __debug__
    init()
    f,b=source(8)
    a=mixed(H,scope(H)|{P8:8},f,banned=b)
    assert a['scope']==[18,H,P8,8] and a['closed']
    return dict(scope=a['scope'],proved_absences=b,cut=a,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if a.check:assert out==json.loads((HERE/'H8JointSupportReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
