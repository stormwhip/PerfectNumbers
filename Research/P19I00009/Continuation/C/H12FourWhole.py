"""Cold h12 exact primary-four whole branch (not the original cell)."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12FourChild as A,H12FourSquare,H12FourFourth
from H20Whole import check


def run():
    assert __debug__
    a=A.run(); k=[18,A.A.H,A.A.P,4]; s=[check('H12FourChildReceipt.json',a)]
    assert a['scope']==k and a['owner']==str(A.B) and a['remaining']==[2,4]
    for e,n,Z in ((2,'H12FourSquare',H12FourSquare),(4,'H12FourFourth',H12FourFourth)):
        z=Z.run();s.append(check(f'{n}Receipt.json',z));assert z['scope']==k+[A.B,e] and z['closed']
    return dict(scope=k,owner=str(A.B),remaining=[],cold_stages=s,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12FourWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
