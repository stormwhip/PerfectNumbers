"""Cold h10 primary-four chi-square subtree complete exact union."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourTertiary as A,H10FourThirdEuler
from H14Lattice import certify
from H20Whole import check


def run():
    assert __debug__
    a=A.run(2);u=a['scope'];assert a['owner']==A.R[2] and a['remaining']==[1,4,6,10,12]
    s=[check('H10FourTertiary2Receipt.json',a)]; z=H10FourThirdEuler.run();s.append(check('H10FourThirdEulerReceipt.json',z))
    assert z['scope']==u+[A.R[2],1] and z['closed'];out=[]
    for e in (4,6,10,12):
        k=u+[A.R[2],e];z=next(z for z in a['cuts'] if z['scope']==k);b=z['linear']
        assert {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and b['closed_interior']
        c=A.run(2,carrier=e,details=True);assert c['scope']==b['scope']==k and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
        assert c['sources'][1]['source']==1 and all(r['closed'] for j,r in enumerate(c['sources']) if j!=1)
        t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
        w=t.pop('wide');assert len(w)==t['oversize'];p=None
        if w:
            assert e==6 and len(w)==16
            p=certify(w,json.loads((HERE/f'H10FourThird2Polys{e}.json').read_bytes()));assert not p['remaining'] and p['checked']['polynomials']==508
        else:assert c['closed_exterior']
        out.append(dict(scope=k,carrier=c,certificate=p,closed=True))
    assert sorted([q['scope'][-1] for q in out]+[1])==a['remaining']
    return dict(scope=u,owner=A.R[2],cold_stages=s,remaining=[],cuts=out,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourTertiary2WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
