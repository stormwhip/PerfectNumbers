"""h16 exact R²/38011^8 terminal with independent interior and exterior roles."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2 as A,H16Child2Low as L
from H10Band import certify


def run():
    a=L.run();key=a['scope']+[A.Q,8];z=next(z for z in a['cuts'] if z['scope']==key);b=z['linear']
    assert {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
    i=L.run(interior=8);assert i['scope']==key and len(i['boxes'])==sum(w['interior_boxes'] for w in b['interior'])==18
    def cert(ws,n):
        d=json.loads((HERE/f'H16Child2Eight{n}Polys.json').read_bytes());r=certify(ws,d,(1000,1));assert r['closed'] and r['root_candidates']==0
        return r
    ci=cert(i['boxes'],'Inside');assert ci['bands']==76
    c=L.run(carrier=8,details=True);assert c['scope']==b['scope']==key and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert c['sources'][0]['closed']
    out=[]
    for j,t in enumerate(c['sources'][1:],1):
        if not t['coordinates']:assert t['closed'];continue
        s=t['scan'];assert not any(s[f] for f in ('guarded','hit_guard','divisors'));w=s.pop('wide');assert len(w)==s['oversize'];r=None
        if w:r=cert(w,f'Outside{j}')
        else:assert t['closed']
        out.append(dict(source=j,certificate=r))
    return dict(scope=key,interior=ci,exterior=out,carrier=c,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16Child2EightReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
