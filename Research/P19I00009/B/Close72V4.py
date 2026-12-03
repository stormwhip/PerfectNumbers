"""Replay a complete h72 primary-owner-height four closure; no wider claim."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from H72V4Child import Q,run as child
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Carrier import compute as carrier
from H72V4Interior import compute as interior
import ManyTargets as V

HERE=Path(__file__).resolve().parent


def main():
    assert __debug__
    # Shared price calculation at the same exact child, targets, and named
    # owners. Each caller builds and authenticates its state before reuse.
    saved=V.cost;memo={}
    def shared(rows,ts,owners=(),*,details=False):
        if not details:return saved(rows,ts,owners,details=details)
        k=tuple(sorted(rows.items())),tuple(ts),tuple(sorted(owners))
        if k not in memo:memo[k]=saved(rows,ts,owners,details=True)
        return memo[k]
    _,_,_=child(2,authenticated_state=True)
    reg=O.owner_registry(); p=BASE[1]
    rows={**seed(72),p:4}
    assert reg(p) and E.state(seed(72))[2]%p==0 and 4 in E.split(seed(72),p)
    assert reg(Q) and R.C.valuation(E.state(rows)[2],Q)==1
    spec=E.split(rows,Q);assert spec==[1,2,4,5,6,8,9,10]
    dead=[]
    for e in spec:
        if e==2:continue
        z=child(e);assert z['spectrum']==spec and z['proved']
        dead.append(e)
        print(json.dumps({'child':e,'floors':z['floors']}),flush=True)
    V.cost=shared
    try:
        assert not named()['linear_named_exterior_open']
        z=free();assert z['checked_euler_coordinates']==360 and z['free_role_excluded']
        z=carrier();assert z['exterior_carrier_closed']
        z=interior();assert not z['interior_open'] and all(b['raw_coordinates']==1843 for b in z['blocks'])
        dead.append(2)
    finally:
        V.cost=saved
    assert sorted(dead)==spec
    doc=json.loads((HERE/'Packets/H72OwnerHigh.json').read_bytes())
    remaining=set(doc['exact_spectrum'])-set(doc['closed'])-{8,10,12}
    assert doc['h']==72 and doc['owner']==p and remaining=={2,4,6}
    print(json.dumps(dict(h=72,primary_owner=p,primary_closed=4,secondary_owner=Q,
                          secondary_closed=spec,h72_status='OPEN',remaining_with_predecessors=[2,6])),flush=True)

if __name__=='__main__':main()
