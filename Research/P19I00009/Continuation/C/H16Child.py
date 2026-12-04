"""Unconditional compulsory 17569 axis below the exact h16 primary square."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16SquareRoles import H,P,R
from Axis import axis,exact
from Scope import prime,S,SIG


def run():
    assert __debug__ and prime(P) and SIG(S,H)%P==0 and prime(R) and SIG(P,2)%R==0
    es,tail=axis(H,R,((P,2),)); rows=[]
    for a in es:
        z=exact(H,((P,2),(R,a)))
        assert z['scope']==[18,H,P,2,R,a]
        rows.append(dict(height=a,strict_roles=z.get('strict_roles',[]),floors=z.get('floors',{}),closed=z['closed']))
    left=[z['height'] for z in rows if not z['closed']]
    assert left==[e for e in range(2,75,2)]+[78]
    return dict(scope=[18,H,P,2],owner=R,axis=es,tail=tail,cuts=rows,remaining=left)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16ChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
