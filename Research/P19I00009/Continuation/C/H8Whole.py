"""Cold reconstruction of exact f18 h8 and the final ordinary 3 valuation split."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H8,H8EulerOne,H8EulerAxis,H8Square,H8JointSupport,H8Low,H8SixLinear,H8SixOther,H8SixLattice
from H20Whole import check
from Scope import O,scope


def run():
    assert __debug__
    h=8; p=H8.P8; stages=[]; old=O.owner_registry
    try:
        a=H8.run((8,10,12,16)); stages.append(check('H8Receipt.json',a))
        assert a['scope']==[18,h] and a['owner']==str(p) and a['axis']==H8.AXIS and a['tail']==37 and a['remaining']==[1,2,6,8]
        b=H8EulerOne.run(); stages.append(check('H8EulerOneReceipt.json',b))
        assert b['scope']==[18,h,p,1] and b['three_exact']==2
        u=H8EulerAxis.run(); stages.append(check('H8EulerAxisReceipt.json',u))
        assert u['scope']==[18,h,p,1,3,2] and u['closed'] and not u['remaining']
        c=H8Square.run(); stages.append(check('H8SquareReceipt.json',c))
        assert c['scope']==[18,h,p,2] and c['closed'] and not c['remaining']
        j=H8JointSupport.run(); stages.append(check('H8JointSupportReceipt.json',j))
        assert j['scope']==[18,h,p,8] and j['closed']
        d=H8Low.run(); stages.append(check('H8LowReceipt.json',d))
        assert d['scope']==[18,h]
        v=d['primary_six_three']; assert v['exact_four']['scope']==[18,h,p,6,3,4] and v['exact_four']['closed']
        assert v['remaining_lower_bound']==6 and v['exact_two']['scope']==[18,h,p,6,3,2]
        # H8Low explicitly proves 3 has at least two fixed returns, and 3
        # is ordinary. Thus only exact 2 or even heights at least 6 remain.
        terminal=[]
        for s in (2,6):
            key=[18,h,p,6]+([3,2] if s==2 else []); e=s if s==2 else None
            sel=lambda r:next(x for x in r['fibers'] if x['three_at_least']==s)
            f=H8SixOther.run(s); stages.append(check('H8SixOtherReceipt.json',f,sel))
            assert f['scope']==f['cut']['scope']==key and f['three_exact']==e and f['three_at_least']==s
            assert {'other','exterior_named'}<=set(f['cut']['strict_roles'])
            g=H8SixLinear.run(s); stages.append(check('H8SixLinearReceipt.json',g,sel))
            assert g['scope']==key and g['three_exact']==e and g['three_at_least']==s and g['closed_interior']
            if s==2:
                z=H8SixLinear.scan(s); stages.append(check('H8SixCarrierReceipt.json',z,sel))
                assert z['three_exact']==2 and z['three_at_least']==2
            else:
                z=H8SixLattice.run(); stages.append(check('H8SixLatticeReceipt.json',z))
                assert z['three_at_least']==6 and not z['remaining']
            assert z['scope']==key and z['role']=='exterior_unnamed_linear_euler' and z['closed_exterior']
            terminal.append(dict(scope=key,three_exact=e,three_at_least=s,
                closed_roles=['other','exterior_named','interior','exterior_unnamed']))
    finally:O.owner_registry=old
    return dict(scope=[18,h],exact_fixed_rows=list(scope(h).items()),closed_cells=[[18,h]],
                primary=dict(owner=str(p),axis=a['axis'],tail=a['tail'],remaining=[]),
                final_primary_height=6,split_prime=3,excluded_exact=[4],terminal_roles=terminal,cold_stages=stages)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true'); a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H8WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
