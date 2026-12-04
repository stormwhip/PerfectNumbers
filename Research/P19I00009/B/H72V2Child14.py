"""Exact h72 primary 2 / Q secondary 14 pricing with certified source factors."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Split import Q,prepare
from H72V2High import reserve
from Domain import E,O,R
from Linear import cost

FACTORS=(3,7,31,41,571,1291,32251,954221,21621577,33306941)
COFACTOR=62494498093596060982935122683780006113083545258975437169439870786372086599330600432992065998228608622288224131033


def run():
    parent,targets,hints,heights=prepare()
    assert 14 in heights
    assert all(O.owner_registry()(p) for p in FACTORS)
    assert prod(FACTORS)*COFACTOR==R.C.sigma(Q,14)
    rows={**parent,Q:14};_,_,D=E.state(rows)
    owners=tuple(sorted(p for p in set(hints)|set(FACTORS) if D%p==0))
    z=reserve(rows,owners)
    if not z['closed']:
        ans=cost(rows,targets,owners)
        z.update(closed=ans is not None and min(ans)>R.B,
                 price_floors=None if ans is None else [len(str(int(bound)))-1 for bound in ans])
    return dict(height=14,owner=Q,certified_source_owners=sorted(set(owners)&set(FACTORS)),**z)

if __name__=='__main__':
    z=run()
    assert z['closed'] and z['price_floors']==[2752,2441]
    print(json.dumps(z),flush=True)
