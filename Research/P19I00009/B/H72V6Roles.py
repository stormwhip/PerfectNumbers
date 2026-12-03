"""Use exact role projections at h72 primary owner height six only."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V6 import authenticated_state
from Domain import BASE,E,O,R,registry,seed
from H72 import spectrum
from Emitter78 import HINTS
from math import prod
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Carrier import compute as carrier
from H72V4Interior import compute as interior
import ManyTargets as V


def authenticated_two():
    assert 2 in spectrum()
    reg=registry();O.owner_registry=lambda:reg
    p=BASE[1];fac=(7,646981,4024507,40043070799)
    assert all(reg(x) for x in fac) and prod(fac)==R.C.sigma(p,2)
    rows={**seed(72),p:2};X,out,D=E.state(rows);targets=(R.T,R.SECOND[12],p)
    gaps=[rows[t]-R.C.valuation(out,t) for t in targets]
    assert gaps==[11,71,1]
    owners=sorted(q for q in set(O.primes(3000))|set(HINTS)|set(fac)|{4737847} if D%q==0)
    assert all(reg(q) for q in owners)
    return rows,targets,owners,gaps


def evaluate(height):
    assert __debug__ and height in (2,6)
    rows,targets,owners,gaps=authenticated_state() if height==6 else authenticated_two()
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
        n=named(state=state);print(json.dumps({'named_remaining':n['linear_named_exterior_open']}),flush=True)
        f=free(state=state)
        print(json.dumps({**f,'free_open':len(f['free_open']),
                          'free_euler_coordinates':len({pair[0] for pair in f['free_open']})}),flush=True)
        c=carrier(state=state)
        print(json.dumps({**c,'carrier':[{k:v for k,v in b.items() if k!='remaining_coords'} for b in c['carrier']]}),flush=True)
        i=interior(state=state);i.pop('rows');print(json.dumps(i),flush=True)
        if height==6:
            assert not n['linear_named_exterior_open']
            assert f['free_role_excluded'] and f['checked_euler_coordinates']==845
            assert c['exterior_carrier_closed'] and all(r['held_both_pairs']==2104 for r in c['carrier'])
            assert not i['interior_open'] and all(r['raw_coordinates']==2784 for r in i['blocks'])
    finally:
        V.cost=old
    return dict(h=72,primary_height=height,closed=not n['linear_named_exterior_open'] and f['free_role_excluded'] and c['exterior_carrier_closed'] and not i['interior_open'])

if __name__=='__main__':
    print(json.dumps(evaluate(int(sys.argv[1]) if len(sys.argv)>1 else 6)),flush=True)
