"""Cold exact h10 primary-four selected child-height terminal role cuts."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourChild as A
from H14Lattice import certify

ES=(14,16,18,20,22)


def run(es=ES):
    assert __debug__
    a=A.run(es);out=[]
    for e,z in zip(es,a['cuts']):
        b=z['linear']; assert b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
        c=A.run((e,),carrier=True,details=True);assert c['scope']==z['scope']==b['scope'] and c['targets']==b['targets']
        assert c['role']=='exterior_unnamed_linear_euler'
        pc=[]
        for t in c['sources']:
            if t['source']!=1:
                assert t['closed'] and t['coordinates']==t['paths']==0;continue
            v=t['scan'];assert v['index']==19 and not any(v[k] for k in ('guarded','hit_guard','divisors'))
            w=v.pop('wide');assert len(w)==v['oversize']
            if w:
                p=certify(w,json.loads((HERE/f'H10FourPolys{e}.json').read_bytes()));assert not p['remaining'];pc.append(p)
            else:assert t['closed'] and v['closed']
        out.append(dict(scope=z['scope'],cuts=z,carrier=c,polynomial_stages=pc,closed=True))
    return dict(scope=a['scope'],cuts=out,exact_heights_excluded=list(es))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(tuple(a.e) or ES)))
    if a.check:assert z==json.loads((HERE/'H10FourCarrierReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
