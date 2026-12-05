"""Cold exact composition for the f18 h18 three compulsory axes and typed role cuts."""
from argparse import ArgumentParser
from pathlib import Path
import json
import runpy
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H18,H18Finer,H18Third,H18Linear,H18Carrier
from H20Whole import check
from Scope import O,scope


def run():
    assert __debug__
    h=18; P,Q,R=H18.P,H18.Q,H18.R; stages=[]
    old=O.owner_registry
    try:
        a=runpy.run_path(str(HERE/'Verify.py'))['verify']((h,))['fibers'][0]
        stages.append(check('Receipt.json',a,lambda z:next(j for j in z['fibers'] if j['scope']==[18,h])))
        assert a['scope']==[18,h] and a['owner']==str(P) and a['axis']==[2,4,6] and a['tail']==14 and a['remaining']==[2]
        b=H18.run((10,12)); stages.append(check('H18Receipt.json',b))
        assert b['scope']==[18,h,P,2] and b['owner']==str(Q) and b['tail']==37 and b['remaining']==[2,4,6,8]
        assert b['axis']==[1,2,4,5,6,8,9,10,12,13,14,16,17,18]
        c=H18Finer.run(); stages.append(check('H18FinerReceipt.json',c))
        assert c['scope']==[18,h,P,2] and c['owner']==str(Q) and c['exact_heights_excluded']==[8]
        d=H18Third.run(); stages.append(check('H18ThirdReceipt.json',d))
        assert d['scope']==[18,h,P,2,Q,2] and d['owner']==str(R) and d['axis']==[1,2,4,5,6,8,9] and d['tail']==19 and d['remaining']==[2]
        final=[]
        for e in (2,4,6):
            key=[18,h,P,2,Q,e]+([R,2] if e==2 else [])
            t=next(x for x in (d if e==2 else b)['cuts'] if x['scope']==key)
            assert {'other','exterior_named'}<=set(t['strict_roles'])
            z=H18Linear.run(e,four=True)
            stages.append(check('H18LinearReceipt.json',z,lambda p:next(x for x in p['fibers'] if x['scope']==key)))
            assert z['scope']==key and z['closed_interior']
            if not z['closed_exterior']:
                assert e==2
                y=H18Carrier.carrier(e)
                stages.append(check('H18CarrierReceipt.json',y))
                assert y['scope']==key and y['role']=='exterior_unnamed_linear_euler' and y['closed_exterior']
                assert y['targets']==z['targets'] and all(s['closed'] for s in y['sources'])
            final.append(dict(scope=key,closed_roles=['other','exterior_named','interior','exterior_unnamed']))
    finally:O.owner_registry=old
    return dict(scope=[18,h],exact_fixed_rows=list(scope(h).items()),closed_cells=[[18,h]],
                axes=[dict(owner=x['owner'],axis=x['axis'],tail=x['tail'],remaining=[]) for x in (a,b,d)],
                terminal_roles=final,cold_stages=stages)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true'); a=ap.parse_args()
    x=json.loads(json.dumps(run()))
    if a.check:assert x==json.loads((HERE/'H18WholeReceipt.json').read_bytes())
    print(json.dumps(x,indent=2))
