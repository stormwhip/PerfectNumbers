"""Cold h16 R4/R6 exact tertiary-height terminal cuts, not their remaining square."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Children46 as A
from H10Band import certify
from H20Whole import check


def run(v):
    assert __debug__ and v in A.Q
    a=A.run(v);st=check(f'H16Child{v}Receipt.json',a);k=a['scope'];out=[]
    assert a['remaining']==[2,4,6,8,10,12]
    for e in (4,6,8,10,12):
        key=k+[A.Q[v],e];z=next(z for z in a['cuts'] if z['scope']==key);b=z['linear']
        assert b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
        c=A.run(v,carrier=e,details=True);assert c['scope']==b['scope']==key and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
        assert c['sources'][1]['source']==1 and all(r['closed'] for j,r in enumerate(c['sources']) if j!=1)
        t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[x] for x in ('guarded','hit_guard','divisors'))
        w=t.pop('wide');assert len(w)==t['oversize'];p=None
        if w:
            p=certify(w,json.loads((HERE/f'H16Child{v}Upper{e}Polys.json').read_bytes()),(1000,1));assert p['closed']
        else:assert c['closed_exterior']
        out.append(dict(scope=key,carrier=c,certificate=p,closed=True))
    done=[x['scope'][-1] for x in out];assert done==a['remaining'][1:]
    return dict(scope=k,owner=a['owner'],cold_stage=st,cuts=out,exact_heights_excluded=done,remaining=[2],closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(A.Q));ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.v)))
    if a.check:assert z==json.loads((HERE/f'H16Child{a.v}UpperReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
