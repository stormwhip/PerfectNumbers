"""Cold terminal closure of exact h12 primary and daughter squares only."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,H12Triple as B
from H20Whole import check


def run():
    assert __debug__
    a=B.run(); b=B.carrier(); key=[18,A.H,A.P,2,A.Q,2]
    steps=[check('H12TripleReceipt.json',a),check('H12TripleCarrierReceipt.json',b)]
    assert a['scope']==key and a['owner']==str(A.R) and a['axis']==[2,4,6,8,10] and a['tail']==21
    assert a['remaining']==[2]
    z=next(t for t in a['cuts'] if t['scope']==key+[A.R,2]); w=z['linear']
    assert {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and w['closed_interior']
    assert b['scope']==w['scope']==z['scope'] and b['targets']==w['targets']
    assert b['role']=='exterior_unnamed_linear_euler' and b['closed_exterior'] and all(t['closed'] for t in b['sources'])
    return dict(scope=key,axis=a['axis'],tail=a['tail'],cold_stages=steps,remaining=[],closed=True,
                last_scope=b['scope'],last_closed_roles=['other','exterior_named','interior','exterior_unnamed'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');x=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if x.check:assert z==json.loads((HERE/'H12DoubleWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
