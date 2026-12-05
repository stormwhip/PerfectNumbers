"""Cold h16 exact child 28/32/36 terminal exterior composition."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Post as A
from H14Lattice import certify


def run():
    assert __debug__
    es=(28,32,36);a=A.run(es);out=[]
    for e,z in zip(es,a['cuts']):
        b=z['linear']; assert z['scope'][-1]==e and b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
        c=A.run((e,),carrier=True,details=True)
        assert c['scope']==b['scope']==z['scope'] and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
        assert c['sources'][1]['source']==1 and all(s['closed'] for j,s in enumerate(c['sources']) if j!=1)
        t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
        w=t.pop('wide');u=None
        if e==28:
            assert len(w)==t['oversize']==8
            u=certify(w,json.loads((HERE/'H16PostPolys28.json').read_bytes()));assert not u['remaining'] and u['checked']['polynomials']==228
        else:assert not w and c['closed_exterior']
        out.append(dict(scope=z['scope'],two_target=z['two_target'],linear=b,carrier=c,certificate=u,closed=True))
    return dict(scope=a['scope'],cuts=out,exact_heights_excluded=list(es))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16PostCarrierReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
