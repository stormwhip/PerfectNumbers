"""Cold complete h16 primary-square child 17569^20 four-role cut."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16ChildSupport,H16Prepaid
from H16SquareRoles import H,P,R
from H14Lattice import certify
from H20Whole import check


def run():
    assert __debug__
    key=[18,H,P,2,R,20]
    a=H16ChildSupport.run(); proof=check('H16ChildSupportReceipt.json',a)
    assert a['cuts'][0]['scope']==key and {'other','exterior_named'}<=set(a['cuts'][0]['cut']['strict_roles'])
    b=H16Prepaid.run(height=20); assert b['scope']==key and b['closed_interior']
    c=H16Prepaid.run(height=20,carrier=True,details=True)
    assert c['scope']==key and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert [z['source'] for z in c['sources']]==[0,1,2,3] and all(c['sources'][i]['closed'] for i in (0,2,3))
    z=c['sources'][1]['scan']; assert z['index']==19 and not any(z[k] for k in ('guarded','hit_guard','divisors'))
    wide=z.pop('wide'); assert len(wide)==z['oversize']==24
    d=certify(wide,json.loads((HERE/'H16TwentyPolys.json').read_bytes())); assert not d['remaining']
    return dict(scope=key,support_price=proof,linear=b,carrier=c,certificate=d,closed=True,
                closed_roles=['other','exterior_named','interior','exterior_unnamed'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16TwentyReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
