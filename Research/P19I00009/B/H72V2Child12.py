"""Exact h72 primary2 secondary12 with fully authenticated sigma factors."""
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H72V2Split import Q,prepare
from Domain import E,O,R,registry
from Linear import cost

FACTORS=(1483,12923,18533256247510026659188955690204419056504769,
         47848934808613804954126775163598895848705003161451659200501316379337777203481)


def run():
    return project(12,FACTORS)


def project(e,factors,*,roles=False,carrier_role=False):
    assert __debug__
    parent,targets,hints,spectrum=prepare(); assert e in spectrum
    v=registry((H/f'Packets/H72V2Child{e}Primes.json',)); old=O.owner_registry()
    O.owner_registry=lambda:lambda p:old(p) or v(p)
    try:
        reg=O.owner_registry(); assert all(reg(p) for p in factors)
        assert prod(factors)==R.C.sigma(Q,e)
        fixed={**parent,Q:e}; _,_,D=E.state(fixed)
        assert all(D%p==0 and p not in fixed for p in factors)
        owners=tuple(sorted({p for p in (*hints,*factors) if D%p==0}))
        bounds=cost(fixed,targets,owners); assert bounds is not None
        z=dict(scope=[12,72,2,Q,e],closed=min(bounds)>R.B,
               factors=list(map(str,factors)),floors=[len(str(int(n)))-1 for n in bounds])
        if roles:
            assert bounds[0]>R.B
            from H72V4Named import compute as named
            from H72V4Free import compute as free
            from H72V4Interior import compute as interior
            state=fixed,targets,owners
            a=named(state=state); b=free(state=state); c=interior(state=state)
            z.update(named_exterior=a['linear_named_exterior_open'],free_count=len(b['free_open']),
                     interior_count=c['interior_open'],interior_digest=c['windows_sha256'])
            if carrier_role:
                from H72V4Carrier import compute as carrier
                d=carrier(state=state)
                z['carrier']=[(item['block'][1],item['pairs'],item['coords']) for item in d['carrier']]
                z['closed']=not (z['named_exterior'] or z['free_count'] or z['interior_count']) and d['exterior_carrier_closed']
        return z
    finally:
        O.owner_registry=lambda:old


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z['closed']
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
