"""Exact source-backed screens for h72 primary 2 / Q secondary 2."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Split import Q,prepare
from H72V2High import reserve
from Domain import E,O,R
from Linear import cost

FACTORS=(3,7,21621577,3531409562053)


def authenticated_state():
    parent,targets,hints,heights=prepare()
    assert 2 in heights and len(set(FACTORS))==len(FACTORS)
    assert all(O.owner_registry()(p) for p in FACTORS) and prod(FACTORS)==R.C.sigma(Q,2)
    rows={**parent,Q:2};_,_,D=E.state(rows)
    owners=tuple(sorted(p for p in set(hints)|set(FACTORS) if D%p==0))
    assert set(FACTORS)<=set(owners)
    return rows,targets,owners


def run():
    rows,targets,owners=authenticated_state();_,_,D=E.state(rows)
    z=reserve(rows,owners)
    if not z['closed']:
        ans=cost(rows,targets,owners)
        z.update(closed=ans is not None and min(ans)>R.B,
                 roles_excluded=ans is not None and ans[0]>R.B,
                 price_floors=None if ans is None else [len(str(int(bound)))-1 for bound in ans])
    return dict(height=2,owner=Q,source_demand={p:R.C.valuation(D,p) for p in FACTORS},**z)

if __name__=='__main__':
    result=run()
    assert result['roles_excluded'] and not result['closed'] and result['price_floors']==[2594,2196]
    print(json.dumps(result),flush=True)
