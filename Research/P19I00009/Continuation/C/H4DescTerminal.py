"""Cold scoped h4 descendant terminal exclusion (not whole parent)."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H4Desc as D
from H10Band import certify


def run(v,e):
    assert __debug__ and (v,e) in ((10,6),(6,8))
    z=D.run(v,heights=(e,))['cuts'][0];b=z['linear'];k=z['scope']
    assert not z['closed'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and b['closed_interior']
    c=D.run(v,carrier=e,details=True);assert c['scope']==b['scope']==k and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert all(x['closed'] for j,x in enumerate(c['sources']) if j!=1)
    s=c['sources'][1]['scan'];assert s['index']==19 and not any(s[x] for x in ('guarded','hit_guard','divisors'))
    w=s.pop('wide')
    if v==10:
        assert len(w)==s['oversize']==140 and all(x[0]==2 for x in w)
        d=certify(w,json.loads((HERE/'H4Desc10Terminal6Polys.json').read_bytes()),(10000,1));assert d['bands']==3392 and d['closed'] and d['root_candidates']==0
    else:
        assert all(t['closed'] for t in c['sources']) and len(w)==s['oversize']==0
        d=None
    return dict(scope=k,linear=b,carrier=c,certificate=d,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',nargs='?',type=int,choices=(10,6),default=10);ap.add_argument('--check',action='store_true');a=ap.parse_args();e={10:6,6:8}[a.v];r=json.loads(json.dumps(run(a.v,e)))
    if a.check:assert r==json.loads((HERE/f'H4Desc{a.v}Terminal{e}Receipt.json').read_bytes())
    print(json.dumps(r,indent=2))
