"""Cold exact four-role composition for h12 primary heights ten and twelve only."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1012Small,H12Linear
from H20Whole import check


def run():
    assert __debug__
    out=[];h=12;p=H1012Small.P[h]
    a=H1012Small.run((h,))['fibers'][0]
    axis=check('H1012SmallReceipt.json',a,lambda r:next(s for s in r['fibers'] if s['scope']==[18,h]))
    assert a['scope']==[18,h] and a['owner']==str(p) and a['axis']==list(range(2,27,2)) and a['tail']==54
    for e in (10,12):
        key=[18,h,p,e]; w=next(s for s in a['cuts'] if s['scope']==key)
        assert {'other','exterior_named'}<=set(w['strict_roles'])
        b=H12Linear.run(e); c=H12Linear.run(e,carrier=True)
        l=[check(f'H12{t}Receipt.json',z,lambda r:next(s for s in r['fibers'] if s['scope']==key)) for t,z in (('Linear',b),('Carrier',c))]
        assert b['scope']==c['scope']==key and b['targets']==c['targets']
        assert b['closed_interior'] and c['closed_exterior'] and c['role']=='exterior_unnamed_linear_euler'
        out.append(dict(scope=key,closed_roles=['other','exterior_named','interior','exterior_unnamed'],cold_stages=l))
    return dict(scope=[18,h],owner=str(p),axis_stage=axis,exact_heights_excluded=[10,12],fibers=out)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12HighReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
