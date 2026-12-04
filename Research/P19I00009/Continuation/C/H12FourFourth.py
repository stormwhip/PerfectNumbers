"""Cold h12 exact primary-four major fourth-power terminal role closure."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12FourChild as A
from H14Lattice import certify
from H20Whole import check


def run():
    assert __debug__
    a=A.run(); h,p=A.A.H,A.A.P;k=[18,h,p,4,A.B,4]; s=check('H12FourChildReceipt.json',a)
    v=next(w for w in a['cuts'] if w['scope']==k); b=v['linear']; assert b['closed_interior'] and {'other','exterior_named'}<=set(v['two_target']['strict_roles'])
    c=A.run(carrier=4,details=True); assert c['scope']==k and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert [w['source'] for w in c['sources']]==[0,1,2] and c['sources'][0]['closed'] and c['sources'][2]['closed']
    z=c['sources'][1]['scan'];assert z['index']==19 and not any(z[f] for f in ('guarded','hit_guard','divisors'))
    wide=z.pop('wide');assert len(wide)==z['oversize']==4
    p=certify(wide,json.loads((HERE/'H12FourFourthPolys.json').read_bytes()));assert not p['remaining'] and p['checked']['polynomials']==116
    return dict(scope=k,axis_stage=s,carrier=c,certificate=p,closed=True,closed_roles=['other','exterior_named','interior','exterior_unnamed'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12FourFourthReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
