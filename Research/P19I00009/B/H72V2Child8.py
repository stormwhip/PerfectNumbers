"""Exact source-backed price check for h72 primary 2 / Q secondary 8."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Split import Q,prepare
from H72V2High import reserve
from Domain import E,O,R
from Linear import cost

FACTORS=((3,2),(7,1),(18253,1),(21621577,1))
COFACTOR=265862344411980621668429874314872929807570821505331262682244061152764067


def authenticated_state():
    assert __debug__
    parent,targets,hints,heights=prepare()
    assert 8 in heights and all(O.owner_registry()(p) for p,_ in FACTORS)
    assert prod(p**e for p,e in FACTORS)*COFACTOR==R.C.sigma(Q,8)
    rows={**parent,Q:8};_,_,D=E.state(rows)
    owners=tuple(sorted(p for p in set(hints)|dict(FACTORS).keys() if D%p==0))
    # The fully certified secondary-2 row is Phi3(Q), hence divides
    # sigma(Q^8). Peel its additional known prime before splitting blocks.
    from H72V2Child2 import FACTORS as PHI3
    assert prod(PHI3)==R.C.sigma(Q,2) and all(O.owner_registry()(p) for p in PHI3)
    assert R.C.sigma(Q,8)%prod(PHI3)==0
    return rows,targets,owners,tuple(sorted(set(owners)|{p for p in PHI3 if D%p==0}))


def run():
    rows,targets,owners,_=authenticated_state();_,_,D=E.state(rows)
    z=reserve(rows,owners)
    if not z['closed']:
        ans=cost(rows,targets,owners)
        z.update(closed=ans is not None and min(ans)>R.B,
                 price_floors=None if ans is None else [len(str(int(bound)))-1 for bound in ans])
    return dict(height=8,owner=Q,source_demand={p:R.C.valuation(D,p) for p,_ in FACTORS},**z)

if __name__=='__main__':
    z=run()
    assert not z['closed'] and z['price_floors']==[2643,2245]
    print(json.dumps(z),flush=True)
