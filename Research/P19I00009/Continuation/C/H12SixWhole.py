"""Cold h12 primary-six exact child-axis composition (not the original cell)."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12SixChild as A,H12SixFourth
from H14Lattice import certify
from H20Whole import check


def terminal(e,a):
    z=next(x for x in a['cuts'] if x['scope']==a['scope']+[A.B,e]);b=z['linear']
    assert b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
    c=A.run(carrier=e,details=True)
    assert c['scope']==z['scope']==b['scope'] and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    p=[]
    for s in c['sources']:
        t=s.get('scan')
        if t is None:
            assert s['closed'] and s['coordinates']==s['paths']==0
            continue
        assert s['source']==1 and t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
        w=t.pop('wide');assert len(w)==t['oversize']
        if w:
            u=certify(w,json.loads((HERE/f'H12SixPolys{e}.json').read_bytes()));assert not u['remaining']
            p.append(dict(source=s['source'],certificate=u))
        else:
            assert s['closed'] and t['closed']
    return dict(scope=z['scope'],carrier=c,polynomial_stages=p,closed=True)


def run():
    assert __debug__
    a=A.run();k=[18,A.A.H,A.A.P,6];s=[check('H12SixChildReceipt.json',a)]
    assert a['scope']==k and a['owner']==str(A.B) and a['remaining']==[2,4,6,8,10,12]
    z=H12SixFourth.run();s.append(check('H12SixFourthReceipt.json',z));assert z['scope']==k+[A.B,4] and z['closed']
    cs=[terminal(e,a) for e in (2,6,8,10,12)]
    assert sorted([w['scope'][-1] for w in cs]+[4])==a['remaining']
    return dict(scope=k,owner=str(A.B),remaining=[],cold_stages=s,cuts=cs,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12SixWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
