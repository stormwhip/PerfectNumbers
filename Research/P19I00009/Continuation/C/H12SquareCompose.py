"""Cold composed exact residual of h12 primary square; no h12 whole-cell claim."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,H12SquareHigh,H12DoubleWhole,H12QEuler,H12QSix
from H20Whole import check


def run():
    assert __debug__
    a=H12SquareHigh.run(); k=[18,A.H,A.P,2]; r=[check('H12SquareHighReceipt.json',a)]
    assert a['scope']==k and a['owner']==str(A.Q) and a['remaining']==[1,2,4,6]
    for e,n,entry in ((1,'H12QEuler',H12QEuler),(2,'H12DoubleWhole',H12DoubleWhole),(6,'H12QSix',H12QSix)):
        z=entry.run();r.append(check(f'{n}Receipt.json',z))
        assert z['scope']==k+[A.Q,e] and z['closed']
    return dict(scope=k,owner=str(A.Q),remaining=[4],exact_heights_excluded=[1,2,5,6,8,9,10,12],cold_stages=r,closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12SquareComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
