"""Bounded near-threshold exact support tests with a wider ordinary factor pool."""
import json,sys
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1OwnerGuard import run as parent
from H1Roadblock import F,O,R,state


def run():
    assert __debug__
    base=parent(True)
    assert base==json.loads((H/'H1OwnerGuardJointReceipt.json').read_bytes())
    scope=sorted((p,e,floor) for p,e,floor in base['joint_floors'] if floor>=2385)
    ps=tuple(p for p in O.primes(100000) if p>1000 and p!=4241)
    reg=O.owner_registry()
    cuts=[]; rest=[]; tests=0
    labels=tuple(map(int,base['open']))
    for p,e,floor in scope:
        rows={**F,p:e};X,_,D=state(rows)
        # Stock O.primes is a complete deterministic trial sieve. Any prime
        # used in a proof bound is separately authenticated here as well.
        owned=[r for r in ps if D%r==0 and R.C.valuation(D,r)%2]
        assert len(set(owned))==len(owned) and all(reg(r) for r in owned)
        assert not set(owned)&set(rows) and all(D%r for r in (3,*(r for r in labels if r<p)))
        # floor is the exact decimal floor of an admitted integer mass lower
        # bound that did not pay these distinct added bases. Retain X*D too.
        z=max(X*D,10**floor)*prod(owned); tests+=len(ps)
        if z>R.B:cuts.append([p,e,owned])
        else:rest.append([p,e,len(str(z))-1])
    return dict(scope=[18,1],fixed_v3=0,prior=base['remaining_pairs'],near=len(scope),
                tested_prime_divisions=tests,excluded=cuts,near_open=rest,
                remaining_pairs=base['remaining_pairs']-len(cuts))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((H/'H1NearReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
