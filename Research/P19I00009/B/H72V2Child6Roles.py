"""Bounded exact role census only for h72 primary 2, secondary 6."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child6 import run
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Carrier import compute as carrier
from H72V4Interior import compute as interior
import ManyTargets as V


def project(state):
    old=V.cost;memo={}
    def shared(rows,targets,owners=(),*,details=False):
        if not details:return old(rows,targets,owners)
        key=(tuple(sorted(rows.items())),tuple(targets),tuple(sorted(owners)))
        if key not in memo:memo[key]=old(rows,targets,owners,details=True)
        return memo[key]
    V.cost=shared
    try:
        n=named(state=state)['linear_named_exterior_open']
        f=free(state=state)
        print(json.dumps(dict(named_remaining=len(n),free_pairs=len(f['free_open']),
                              free_euler_coordinates=len({j for j,_ in f['free_open']}),free_caps=f['checked_euler_coordinates'])),flush=True)
        c=carrier(state=state)
        for block in c['carrier']:block.pop('remaining_coords')
        print(json.dumps(c),flush=True)
        i=interior(state=state);i.pop('rows')
        print(json.dumps(i),flush=True)
        assert not n and f['free_role_excluded'] and f['checked_euler_coordinates']==444
        assert c['exterior_carrier_closed'] and all(b['held_both_pairs']==12469 for b in c['carrier'])
        assert not i['interior_open'] and all(b['raw_coordinates']==1098 for b in i['blocks'])
        return dict(h=72,primary_height=2,secondary_height=6,
                    closed=not n and f['free_role_excluded'] and c['exterior_carrier_closed'] and not i['interior_open'])
    finally:
        V.cost=old

if __name__=='__main__':print(json.dumps(run(project)),flush=True)
