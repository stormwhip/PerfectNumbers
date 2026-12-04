"""Cold composition of exact f18,h14, with standard-library-only divisor bounds."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1416,H14Square,H14Lattice,H20Interior,DoubleSupport
from H20Whole import check
from Scope import O,scope


def run():
    assert __debug__
    h=14; p,q=H14Square.P,H14Square.Q; stages=[]
    old=O.owner_registry
    try:
        a=H1416.run((h,))['fibers'][0]
        stages.append(check('H1416Receipt.json',a,lambda z:next(w for w in z['fibers'] if w['scope']==[18,h])))
        assert a['scope']==[18,h] and a['owner']==str(p) and a['axis']==[2,4,6,8,10,12,14] and a['tail']==29 and a['remaining']==[2]
        b=H14Square.run(); stages.append(check('H14SquareReceipt.json',b))
        assert b['scope']==[18,h,p,2] and b['owner']==str(q) and b['axis']==[2,4,6] and b['tail']==14 and b['remaining']==[2]
        key=[18,h,p,2,q,2]
        price=DoubleSupport.run((h,),(h,))['fibers'][0]
        stages.append(check('DoubleSupportReceipt.json',price,lambda z:next(w for w in z['fibers'] if w['scope']==key)))
        assert price['scope']==price['cut']['scope']==key and set(price['cut']['strict_roles'])=={'other','exterior_named'}
        assert price['cut']['counts']['exterior_named']==0
        i=H20Interior.run(h=h); stages.append(check('H14InteriorReceipt.json',i))
        assert i['scope']==key and i['role']=='interior_unnamed_linear_euler' and i['closed_interior']
        e=H14Lattice.run(); stages.append(check('H14LatticeReceipt.json',e))
        assert e['scope']==key and e['role']=='exterior_unnamed_linear_euler' and e['closed_exterior'] and not e['remaining']
    finally:O.owner_registry=old
    return dict(scope=[18,h],exact_fixed_rows=list(scope(h).items()),closed_cells=[[18,h]],
                primary=dict(owner=str(p),axis=a['axis'],tail=a['tail'],remaining=[]),
                square=dict(owner=str(q),axis=b['axis'],tail=b['tail'],remaining=[]),
                double_square=dict(scope=key,closed_roles=['other','exterior_named','interior','exterior_unnamed']),
                cold_stages=stages)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true'); a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H14WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
