"""Bounded h70 (12,12) exterior projections on authenticated three-target state."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H70Child12Interior import authenticated_state,run as interior
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Carrier import compute as carrier
import ManyTargets as V


def run():
    state=authenticated_state()[:3];old=V.cost;memo={}
    def shared(r,t,o=(),*,details=False):
        if not details:return old(r,t,o)
        key=(tuple(sorted(r.items())),tuple(t),tuple(sorted(o)))
        if key not in memo:memo[key]=old(r,t,o,details=True)
        return memo[key]
    V.cost=shared
    try:
        a=named(state=state);b=free(state=state);c=carrier(state=state,block_count=4)
        i=interior()
        assert i['interior_closed'] and all(z['counts']['price_coordinates']==2543 for z in i['stats'])
        return dict(scope=i['scope'],interior_closed=True,named_exterior=len(a['linear_named_exterior_open']),
                    free_caps=b['checked_euler_coordinates'],free_pairs=len(b['free_open']),
                    carriers=[{k:v for k,v in z.items() if k!='remaining_coords'} for z in c['carrier']],
                    closed=not a['linear_named_exterior_open'] and b['free_role_excluded'] and c['exterior_carrier_closed'])
    finally:
        V.cost=old

if __name__=='__main__':
    result=run()
    assert result['closed'] and result['free_caps']==0
    assert [(b['block'][1],b['block'][2]) for b in result['carriers']]==[(13,433),(71,349),(13,131),(13,123)]
    print(json.dumps(result),flush=True)
