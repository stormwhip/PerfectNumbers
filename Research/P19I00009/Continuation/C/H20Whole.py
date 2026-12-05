"""Cold composition of the complete exact f18,h20 cell; no global entry is run."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import runpy
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H20High,H20Eight,H20Square,H20Interior,H20Exterior,DoubleSupport
from Scope import O,scope


def check(label,result,select=lambda a:a):
    path=HERE/label
    book=select(json.loads(path.read_bytes()))
    assert json.loads(json.dumps(result))==book,(label,'cold recomputation differs')
    norm=path.read_bytes().replace(b'\r\n',b'\n')
    return dict(receipt=label,sha256=sha256(norm).hexdigest())


def run():
    assert __debug__
    stages=[]; h=20; p,q=H20Square.P,H20Square.Q
    old=O.owner_registry
    try:
        s=runpy.run_path(str(HERE/'Verify.py'))['verify']((h,))['fibers'][0]
        stages.append(check('Receipt.json',s,lambda z:next(w for w in z['fibers'] if w['scope']==[18,h])))
        assert s['scope']==[18,h] and s['owner']==str(p) and s['axis']==[2,4,6,8,10,12] and s['tail']==28
        assert s['remaining']==[2,4,6,8]
        hi=H20High.run(); stages.append(check('H20HighReceipt.json',hi))
        assert hi['scope']==[18,h] and hi['owner']==str(p) and hi['exact_heights_excluded']==[4,6]
        a=H20Eight.run(); stages.append(check('H20EightReceipt.json',a))
        assert a['scope']==[18,h,p,8] and a['closed']
        z=H20Square.run(); stages.append(check('H20SquareReceipt.json',z))
        assert z['scope']==[18,h,p,2] and z['owner']==str(q) and z['axis']==[2,4,6,8] and z['tail']==19 and z['remaining']==[2]
        key=[18,h,p,2,q,2]
        price=DoubleSupport.run((h,),(h,))['fibers'][0]
        stages.append(check('DoubleSupportReceipt.json',price,lambda z:next(w for w in z['fibers'] if w['scope']==key)))
        assert price['scope']==key and price['cut']['scope']==key
        assert set(price['cut']['strict_roles'])=={'other','exterior_named'}
        assert price['cut']['counts']['exterior_named']==0
        inte=H20Interior.run(h=h); stages.append(check('H20InteriorReceipt.json',inte))
        assert inte['scope']==key and inte['role']=='interior_unnamed_linear_euler' and inte['closed_interior']
        exte=H20Exterior.run(h=h,mitm=True); stages.append(check('H20ExteriorMITMReceipt.json',exte))
        assert exte['scope']==key and exte['role']=='exterior_unnamed_linear_euler' and exte['closed_exterior']
        assert all(w['closed'] for w in exte['sources'])
    finally:O.owner_registry=old
    return dict(scope=[18,h],exact_fixed_rows=list(scope(h).items()),closed_cells=[[18,h]],
                primary=dict(owner=str(p),axis=s['axis'],tail=s['tail'],remaining=[]),
                square=dict(owner=str(q),axis=z['axis'],tail=z['tail'],remaining=[]),
                double_square=dict(scope=key,closed_roles=['other','exterior_named','interior','exterior_unnamed']),
                cold_stages=stages)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true'); a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H20WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
