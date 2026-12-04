"""Cold exact h12 primary-square daughter fourth-power terminal role cut."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A
from H14Lattice import certify
from H20Whole import check


def run():
    assert __debug__
    k=[18,A.H,A.P,2,A.Q,4];a=A.run(); p=check('H12SquareReceipt.json',a)
    z=next(w for w in a['cuts'] if w['scope']==k)
    assert {'other','exterior_named'}<=set(z['cut']['strict_roles'])
    b=A.linear(4);c=A.linear(4,carrier=True,details=True)
    assert b['scope']==c['scope']==k and b['targets']==c['targets'] and b['closed_interior']
    assert c['role']=='exterior_unnamed_linear_euler' and [w['source'] for w in c['sources']]==[0,1,2]
    assert c['sources'][0]['closed'] and c['sources'][2]['closed']
    t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[q] for q in ('guarded','hit_guard','divisors'))
    wide=t.pop('wide');assert len(wide)==t['oversize']==60
    m=certify(wide,json.loads((HERE/'H12QFourPolys.json').read_bytes()));assert not m['remaining'] and m['checked']['polynomials']==1804
    return dict(scope=k,axis_stage=p,linear=b,carrier=c,certificate=m,closed=True,
                closed_roles=['other','exterior_named','interior','exterior_unnamed'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12QFourReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
