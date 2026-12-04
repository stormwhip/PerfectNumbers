"""Cold replay for h72 primary 2 / Q secondary 4 only."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child4Carrier import authenticated,screen
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Interior import compute as interior
import ManyTargets as V


def project(state):
    original=V.cost
    memo={}
    def shared(r,t,o=(),*,details=False):
        if not details:return original(r,t,o)
        key=(tuple(sorted(r.items())),tuple(t),tuple(sorted(o)))
        if key not in memo:memo[key]=original(r,t,o,details=True)
        return memo[key]
    V.cost=shared
    try:
        assert not named(state=state)['linear_named_exterior_open']
        assert free(state=state)['free_role_excluded']
        assert not interior(state=state)['interior_open']
        b=screen(state)
        assert [(z['index'],z['stats']['crt']) for z in b]==[(13,660),(73,390)]
        assert all(z['closed'] and z['complete'] for z in b)
    finally:
        V.cost=original
    return dict(h=72,primary_height=2,secondary_height=4,closed=True)

if __name__=='__main__':
    assert __debug__
    print(json.dumps(authenticated(project)),flush=True)
