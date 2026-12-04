"""Cold exact h10 primary-square composition, not the whole original h10 cell."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Euler as A,H10Square as B,H10Triple,H10SquareEven,H10SquareTwelve
from H20Whole import check


def run():
    assert __debug__
    k=[18,A.H,A.P,2]; a=B.run();steps=[check('H10SquareReceipt.json',a)]
    assert a['scope']==k and a['owner']==str(B.Q) and a['remaining']==[2,4,6,12]
    for e,n,r in ((2,'H10Triple',H10Triple.run),(4,'H10SquareEven4',lambda:H10SquareEven.run(4)),
                  (6,'H10SquareEven6',lambda:H10SquareEven.run(6)),(12,'H10SquareTwelve',H10SquareTwelve.run)):
        z=r();steps.append(check(f'{n}Receipt.json',z));assert z['scope']==k+[B.Q,e] and z['closed']
    return dict(scope=k,owner=str(B.Q),remaining=[],cold_stages=steps,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10SquareWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
