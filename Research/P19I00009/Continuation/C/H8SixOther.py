"""Named exterior and other roles of the two exact h8 P^6 3-adic alternatives."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18Linear import h8_context
from H8Low import P8
from Multi import mixed


def run(a):
    assert __debug__ and a in (2,6)
    key,rows,known,ts,s=h8_context(a==2,high=a==6)
    z=mixed(8,rows,known,banned=s['absent_bases'],lower=s.get('height_lower_bounds',()))
    assert z['scope']==key and tuple(z['targets'])==ts and z['counts']['exterior_named']==0
    assert {'other','exterior_named'}<=set(z['strict_roles'])
    return dict(scope=key,three_exact=a if a==2 else None,three_at_least=a,support=s,cut=z)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('a',type=int,choices=(2,6));ap.add_argument('--check',action='store_true');x=ap.parse_args()
    r=json.loads(json.dumps(run(x.a)))
    if x.check:assert r==next(y for y in json.loads((HERE/'H8SixOtherReceipt.json').read_bytes())['fibers'] if y['three_at_least']==x.a)
    print(json.dumps(r,indent=2))
