"""Cold three exact h16 child typed certificates for 12,18,30 only."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16LargeChild as A
from H14Lattice import certify


def run():
    assert __debug__
    es=(12,18,30); a=A.run(es); w=[]
    for e,z in zip(es,a['cuts']):
        b=z['linear'];assert b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
        c=A.run((e,),carrier=True,details=True)
        assert c['scope']==b['scope']==z['scope'] and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
        assert c['sources'][1]['source']==1 and all(x['closed'] for i,x in enumerate(c['sources']) if i!=1)
        t=c['sources'][1]['scan']; assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
        v=t.pop('wide'); p=None
        if e==12:
            assert len(v)==t['oversize']==28
            p=certify(v,json.loads((HERE/'H16MorePolys.json').read_bytes()));assert not p['remaining'] and p['checked']['polynomials']==884
        else:
            assert c['closed_exterior'] and not v
        w.append(dict(scope=z['scope'],two_target=z['two_target'],linear=b,carrier=c,certificate=p,closed=True))
    return dict(scope=a['scope'],cuts=w,exact_heights_excluded=list(es))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16MoreCarrierReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
