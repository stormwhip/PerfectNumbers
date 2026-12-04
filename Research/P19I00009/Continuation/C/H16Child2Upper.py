"""h16 R²/38011 higher exact leaves closed, remaining low cells explicit."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2 as A,H16Child2Low as L
from H20Whole import check
from H10Band import certify

# Prefer independent thin base receipts where a strengthened factor package is unnecessary.
BASE=(12,20,26,30,36)
LOW=(10,16,18)


def run():
    a=A.run();b=L.run();st=[check('H16Child2Receipt.json',a),check('H16Child2LowReceipt.json',b)];r=set(a['remaining']);r-=set(b['exact_heights_excluded']);out=[]
    assert a['scope']==b['scope'] and a['owner']==b['owner'] and a['axis']==b['axis'] and a['tail']==b['tail']
    for es,u,fn in ((BASE,a,A.run),(LOW,b,L.run)):
        for e in es:
            key=a['scope']+[A.Q,e];z=next(c for c in u['cuts'] if c['scope']==key);lin=z['linear']
            assert lin['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and e in r
            c=fn(carrier=e,details=True);assert c['scope']==lin['scope']==key and c['targets']==lin['targets'] and c['role']=='exterior_unnamed_linear_euler'
            assert c['sources'][1]['source']==1 and all(t['closed'] for j,t in enumerate(c['sources']) if j!=1)
            t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
            w=t.pop('wide');assert len(w)==t['oversize'];q=None
            if w:
                q=certify(w,json.loads((HERE/f'H16Child2Upper{e}Polys.json').read_bytes()),(1000,1));assert q['closed'] and q['root_candidates']==0
            else:assert c['closed_exterior']
            out.append(dict(scope=key,carrier=c,certificate=q,closed=True));r.remove(e)
    assert r=={2,4,6,8}
    return dict(scope=a['scope'],owner=a['owner'],cold_stages=st,cuts=out,
                exact_heights_excluded=sorted(set(a['axis'])-r),remaining=sorted(r),closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16Child2UpperReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
