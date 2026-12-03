"""Exact nested h72 exponent two: named/free/interior role census."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child2 import authenticated_state
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Interior import compute as interior
from H72V4Carrier import compute as carrier


def run():
    assert __debug__
    state=authenticated_state()
    n=named(state=state); f=free(state=state); i=interior(state=state)
    assert not n['linear_named_exterior_open'] and f['free_role_excluded']
    assert i['interior_open']==7 and i['windows_sha256']=='746d018330f6597cad14e9699efc684d9386b1f827dbfd065626f0c6d1595ddb'
    tight=interior(5000,state=state,tighten=True); c=carrier(state=state)
    assert not tight['interior_open'] and not tight['rows']
    assert len(tight['blocks'])==2 and sum(x.get('divisions',0) for x in tight['blocks'])==9961
    exterior=[(r['block'][1],r['pairs'],r['coords']) for r in c['carrier']]
    assert exterior==[(13,136461,631),(73,102009,496)] and not c['exterior_carrier_closed']
    return dict(scope=[12,72,2,40043070799,2],named_exterior=0,free_exterior=0,
                prior_interior=i['interior_open'],interior_count=tight['interior_open'],
                interior_stats=tight['blocks'],carrier_exterior=exterior,closed=False)


if __name__=='__main__':print(json.dumps(run(),sort_keys=True,separators=(',',':')))
