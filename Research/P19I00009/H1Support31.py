"""Reconstruct exact least-extra-prime branches of h1 with v3=0."""
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Roadblock import F,O,R,run as roadblock
from H1F18 import state


def run():
    assert __debug__
    parent=roadblock()
    assert parent==json.loads((H/'H1RoadblockReceipt.json').read_bytes())
    row=parent['branches'][0]
    assert row['height']==0 and row['status']=='forces_additional_prime'
    forced=set(row['fixed'])|set(row['named'])
    small=tuple(p for p in O.primes(1000) if p not in F and p!=3)
    reg=O.owner_registry(); assert all(reg(p) for p in small)
    labels=[p for p in small if p<row['distinct_prime_bound'] and p not in forced]
    assert len(labels)==31
    payoff=(*small,4241); assert 4241 not in small and reg(4241)
    X0,_,D0=state(F)
    out={}; stats={k:0 for k in ('admitted','state_conflict','absent_output','abundant','intrinsic','open')}
    for i,p in enumerate(labels):
        remaining=[]; banned={3,*labels[:i]}; c=R.C.valuation(D0,p)
        for e in range(max(2,c+c%2),(R.B//X0).bit_length()+1,2):
            if X0*D0*p**(e-c)>R.B:break
            stats['admitted']+=1
            child=state({**F,p:e})
            if child is None:stats['state_conflict']+=1;continue
            X,Z,D=child
            if any(D%q==0 for q in banned):stats['absent_output']+=1;continue
            lower={**F,p:e}
            for r in payoff:
                k=R.C.valuation(D,r)
                if k:lower[r]=max(lower.get(r,0),k+k%2)
            if prod(R.C.sigma(r,k) for r,k in lower.items())>2*prod(r**k for r,k in lower.items()):
                stats['abundant']+=1;continue
            premium=prod(r for r in small if R.C.valuation(D,r)%2)
            if X*D*premium>R.B:stats['intrinsic']+=1;continue
            remaining.append(e);stats['open']+=1
        out[str(p)]=remaining
    assert stats['admitted']==sum(v for k,v in stats.items() if k!='admitted')
    return dict(scope=[18,1],fixed_v3=0,least_extra_prime_labels=labels,stats=stats,open=out)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((H/'H1Support31Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
