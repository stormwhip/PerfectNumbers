"""Exact support split for f18 h1; no whole coverage claim."""
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H9F18 import O,R,T,S,cost,state,floor,split

F={19:30,T:18,S:1}


def run():
    assert __debug__
    reg=O.owner_registry(); assert all(reg(p) for p in (*F,3,5,7,11,13,31,43,4241))
    assert R.C.sigma(19,30)==T and R.C.sigma(T,18)%S==0 and R.C.sigma(S,1)==2*5*4241
    assert S%4==1
    sig=R.C.sigma
    def abundant(rows):return prod(sig(p,e) for p,e in rows.items())>2*prod(p**e for p,e in rows.items())
    lower={**F,5:2,4241:2}
    assert sig(3,2)==13 and sig(3,4)==11**2
    assert abundant({**lower,3:2,13:2}) and abundant({**lower,3:4,11:2})
    bans=[7,11,13,31,43]
    assert all(abundant({**lower,3:6,p:2}) for p in bans)
    X,Z,D=state(F); assert D%3 and all(D%p==0 for p in (5,4241))
    small=tuple(p for p in O.primes(1000) if p not in F and p!=3)
    assert all(reg(p) for p in small)
    def abundance_cut(e):
        x,z,d=state({**F,3:e})
        trial={**lower,3:e}
        for p in small:
            c=R.C.valuation(d,p)
            if c:trial[p]=max(trial.get(p,0),c+c%2)
        return abundant(trial)
    pu=2
    candidates=[]; excluded=[]; abundance=[]
    while 3**pu*X*D<=R.B:
        out=sig(3,pu)
        if pu<6 or any(out%p==0 for p in bans) or state({**F,3:pu}) is None:excluded.append(pu)
        elif abundance_cut(pu):abundance.append(pu)
        else:candidates.append(pu)
        pu+=2
    prices=cost(F,(T,S),(5,4241)); assert prices is not None
    return dict(scope=[18,1],ordinary_floor=floor(prices[0]),v3_open=[0,*candidates],
                v3_excluded=excluded,v3_abundance_excluded=abundance,v3_tail=pu,conditional_bans=bans)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((H/'H1F18Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
