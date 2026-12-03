"""Use exact role projections at h72 primary owner height six only."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V6 import authenticated_state
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Carrier import compute as carrier
from H72V4Interior import compute as interior
import ManyTargets as V


def main():
    assert __debug__
    rows,targets,owners,gaps=authenticated_state()
    state=rows,targets,owners
    # Arithmetic results are reused only on identical exact hypotheses.
    old=V.cost; cache={}
    def shared(r,t,o=(),*,details=False):
        if not details:return old(r,t,o,details=False)
        k=(tuple(sorted(r.items())),tuple(t),tuple(sorted(o)))
        if k not in cache:cache[k]=old(r,t,o,details=True)
        return cache[k]
    V.cost=shared
    try:
        n=named(state=state);assert not n['linear_named_exterior_open'];print(json.dumps({'named_remaining':n['linear_named_exterior_open']}),flush=True)
        f=free(state=state);assert f['free_role_excluded'] and f['checked_euler_coordinates']==845;print(json.dumps(f),flush=True)
        c=carrier(state=state);assert c['exterior_carrier_closed'] and all(r['held_both_pairs']==2104 for r in c['carrier']);print(json.dumps(c),flush=True)
        i=interior(state=state);assert not i['interior_open'] and all(r['raw_coordinates']==2784 for r in i['blocks']);i.pop('rows');print(json.dumps(i),flush=True)
    finally:
        V.cost=old
    print(json.dumps(dict(h=72,primary_height=6,closed=not n['linear_named_exterior_open'] and f['free_role_excluded'] and c['exterior_carrier_closed'] and not i['interior_open'])),flush=True)

if __name__=='__main__':main()
