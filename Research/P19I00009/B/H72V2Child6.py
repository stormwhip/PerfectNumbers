"""Exact source-backed price check for h72 primary 2 / Q secondary 6."""
import json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Split import Q,prepare
from H72V2High import reserve
from Domain import E,O,R
from Linear import cost

LARGE=243874902800824132301969276300415559788605636651
FACTORS=(29,36541,52067,306377,LARGE)
WITNESSES=((2,1,2),(5,2,3),(7,1,2),(47,1,2),(99571,1,2),(16609217360135989,1,2))


def run(project=None):
    assert __debug__
    parent,targets,hints,heights=prepare()
    assert 6 in heights
    old=O.owner_registry; reg=old()
    F=prod(p**e for p,e,_ in WITNESSES)
    assert (LARGE-1)%F==0 and F*F>LARGE
    assert all(reg(p) and pow(a,LARGE-1,LARGE)==1 and gcd(pow(a,(LARGE-1)//p,LARGE)-1,LARGE)==1 for p,_,a in WITNESSES)
    assert all(reg(p) for p in FACTORS[:-1]) and prod(FACTORS)==R.C.sigma(Q,6)
    O.owner_registry=lambda:lambda p:p==LARGE or reg(p)
    try:
        rows={**parent,Q:6};_,_,D=E.state(rows)
        owners=tuple(sorted(p for p in set(hints)|set(FACTORS) if D%p==0))
        assert LARGE in owners
        if project is not None:return project((rows,targets,owners))
        z=reserve(rows,owners)
        if not z['closed']:
            ans=cost(rows,targets,owners)
            z.update(closed=ans is not None and min(ans)>R.B,
                     price_floors=None if ans is None else [len(str(int(bound)))-1 for bound in ans])
    finally:
        O.owner_registry=old
    return dict(height=6,owner=Q,source_demand={p:R.C.valuation(D,p) for p in FACTORS},**z)

if __name__=='__main__':
    z=run()
    assert not z['closed'] and z['price_floors']==[2725,2291]
    print(json.dumps(z),flush=True)
