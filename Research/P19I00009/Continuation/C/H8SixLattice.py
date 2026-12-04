"""Cold exact quadratic divisor certificates for h8 P^6, v3>=6 exterior."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18Linear import H8,P8,h8_context
from H18Carrier import scan_carrier
from H14Lattice import certify


def run():
    assert __debug__
    r=scan_carrier(*h8_context(high=True),details=True)
    assert r['scope']==[18,H8,P8,6] and r['role']=='exterior_unnamed_linear_euler'
    assert [s['source'] for s in r['sources']]==[0,1,2] and all(r['sources'][i]['closed'] for i in (0,2))
    a=r['sources'][1]['scan']; assert a['index']==19 and not any(a[k] for k in ('guarded','hit_guard','divisors'))
    wide=a.pop('wide'); assert len(wide)==a['oversize']==218
    z=certify(wide,json.loads((HERE/'H8SixLatticePolys.json').read_bytes()))
    return dict(scope=r['scope'],role=r['role'],three_at_least=6,guarded_scan=r,**z,closed_exterior=not z['remaining'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true'); a=ap.parse_args()
    r=json.loads(json.dumps(run()))
    if a.check:assert r==json.loads((HERE/'H8SixLatticeReceipt.json').read_bytes())
    print(json.dumps(r,indent=2))
