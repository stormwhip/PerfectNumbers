"""Cold completion of the h16 R²/38011^4,^6 fourth-owner axes."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2Fourth as A
from H20Whole import check
from H10Band import certify


def run(v):
    assert v in (4,6)
    a=A.run(v);key=a['scope']+[A.Q[v],2];st=check(f'H16Child2Fourth{v}Receipt.json',a)
    assert a['remaining']==[2]
    z=next(z for z in a['cuts'] if z['scope']==key);b=z['linear']
    assert b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
    c=A.run(v,carrier=2,details=True);assert c['scope']==b['scope']==key and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert all(t['closed'] for j,t in enumerate(c['sources']) if j!=1)
    t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'));w=t.pop('wide');assert len(w)==t['oversize'];d=None
    if w:
        d=certify(w,json.loads((HERE/f'H16Child2Fourth{v}TerminalPolys.json').read_bytes()),(1000,1));assert d['closed'] and d['root_candidates']==0
    else:assert c['closed_exterior']
    return dict(scope=a['scope'],cold_stage=st,terminal_scope=key,carrier=c,certificate=d,remaining=[],closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=(4,6));ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.v)))
    if a.check:assert z==json.loads((HERE/f'H16Child2Fourth{a.v}WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
