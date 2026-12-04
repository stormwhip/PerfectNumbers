"""Cold full fourth-owner proof under h16 R4/R6 tertiary square only."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Fourth46 as A
from H10Band import certify
from H20Whole import check


def run(v):
    assert __debug__ and v in A.Q
    a=A.run(v);stage=check(f'H16Fourth{v}Receipt.json',a);k=a['scope'];out=[]
    expect=[2,4,6,8,10,12] if v==4 else [2,4]
    assert a['remaining']==expect
    def cert(ws,n):
        z=certify(ws,json.loads((HERE/f'H16Fourth{v}{n}Polys.json').read_bytes()),(1000,1))
        assert z['closed'] and z['root_candidates']==0
        return z
    for e in expect:
        key=k+[A.Q[v],e];z=next(z for z in a['cuts'] if z['scope']==key);b=z['linear']
        assert {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
        i=None
        if not b['closed_interior']:
            r=A.run(v,interior=e);ws=r['boxes'];assert r['scope']==key and len(ws)==sum(x['interior_boxes'] for x in b['interior'])
            i=cert(ws,f'Inside{e}')
        c=A.run(v,carrier=e,details=True);assert c['scope']==b['scope']==key and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
        assert c['sources'][1]['source']==1 and all(r['closed'] for j,r in enumerate(c['sources']) if j!=1)
        t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[x] for x in ('guarded','hit_guard','divisors'))
        w=t.pop('wide');assert len(w)==t['oversize'];p=None
        if w:p=cert(w,f'Outside{e}')
        else:assert c['closed_exterior']
        out.append(dict(scope=key,interior_certificate=i,carrier=c,exterior_certificate=p,closed=True))
    assert [x['scope'][-1] for x in out]==expect
    return dict(scope=k,owner=a['owner'],cold_stage=stage,cuts=out,exact_heights_excluded=expect,remaining=[],closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(A.Q));ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.v)))
    if a.check:assert z==json.loads((HERE/f'H16Fourth{a.v}WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
