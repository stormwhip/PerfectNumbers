"""Exact linear placement projections for h72 primary 2 / secondary 8."""
from hashlib import sha256
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child8 import authenticated_state
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Carrier import compute as carrier
from H72V4Interior import compute as interior
import ManyTargets as V


def main():
    assert __debug__
    rows,targets,_,owners=authenticated_state();state=(rows,targets,owners)
    old=V.cost;memo={}
    def shared(r,t,o=(),*,details=False):
        if not details:return old(r,t,o)
        key=(tuple(sorted(r.items())),tuple(t),tuple(sorted(o)))
        if key not in memo:memo[key]=old(r,t,o,details=True)
        return memo[key]
    V.cost=shared
    try:
        n=named(state=state)['linear_named_exterior_open']
        f=free(state=state);pairs=f['free_open']
        print(json.dumps(dict(named_open=len(n),free_caps=f['checked_euler_coordinates'],free_pairs=len(pairs),free_coordinates=len({j for j,_ in pairs}))),flush=True)
        c=carrier(state=state,block_count=3)
        for b in c['carrier']:
            coords=b['remaining_coords']
            if '--windows' not in sys.argv:b.pop('remaining_coords')
            b['coordinates_sha256']=sha256(json.dumps(coords,separators=(',',':')).encode()).hexdigest()
        print(json.dumps(c),flush=True)
        i=interior(state=state,tighten=True,allow_phi9=True,limit=5000)
        if '--windows' not in sys.argv:i.pop('rows')
        print(json.dumps(i),flush=True)
        assert not n and not pairs and f['checked_euler_coordinates']==608
        assert [(b['block'][1],b['pairs']) for b in c['carrier']]==[(13,2294),(73,0),(9,0)]
        assert not i['interior_open'] and all(b['raw_coordinates']==1284 for b in i['blocks'])
        return dict(h=72,primary_height=2,secondary_height=8,closed=not(n or pairs or not c['exterior_carrier_closed'] or i['interior_open']))
    finally:
        V.cost=old

if __name__=='__main__':print(json.dumps(main()),flush=True)
