"""Cold closure of h12's exact primary square, not of the original cell."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,H12SquareCompose,H12QFour
from H20Whole import check


def run():
    assert __debug__
    a=H12SquareCompose.run();b=H12QFour.run(); key=[18,A.H,A.P,2]
    s=[check('H12SquareComposeReceipt.json',a),check('H12QFourReceipt.json',b)]
    assert a['scope']==key and a['owner']==str(A.Q) and a['remaining']==[4]
    assert b['scope']==key+[A.Q,4] and b['closed']
    return dict(scope=key,remaining=[],last_scope=b['scope'],closed=True,cold_stages=s)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12SquareWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
