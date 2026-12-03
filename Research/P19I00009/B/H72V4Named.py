"""Exact return-aware named-emitter projection for h72 primary 4 / Q height 2."""
from bisect import bisect_right
from fractions import Fraction
from itertools import product
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import E,R
from H72V4Child import run as child
from Linear import divisors,part
from Emitter78 import parity_floor
import ManyTargets as V


def compute(*, state=None):
    rows,ts,owners=child(2,authenticated_state=True) if state is None else state
    X,out,D=E.state(rows);B=R.B
    raw,worst,prices,_,gaps=V.cost(rows,ts,owners,details=True)
    assert raw>B*worst and set(prices)==set(owners) and not any(e%2 for e in rows.values())
    Z=D//prod(p**R.C.valuation(D,p) for p in owners)
    blocks=[gcd(part(p,d),Z) for p,e in rows.items() for d in divisors(e+1)[1:]]
    blocks=[c for c in blocks if c>1]
    assert prod(blocks)==Z and all(gcd(c,d)==1 for i,c in enumerate(blocks) for d in blocks[i+1:])
    parity=prod(parity_floor(c) for c in blocks)
    powers=[[p**a for a in range(g+1)] for p,g in zip(ts,gaps)]
    # μ is a least input top-up, independent of the returned target mass.
    # Exact ordinary options retain BOTH bounds instead of choosing one.
    opts={};mins={}
    for p in owners:
        c=R.C.valuation(D,p);data=[]
        for e in range(c+c%2,(B//X).bit_length()+1,2):
            extra=p**(e-c)
            if extra>B//(X*D):break
            sigma=R.C.sigma(p,e)
            if any(R.C.valuation(sigma,t)+R.C.valuation(out,t)>h for t,h in rows.items()):continue
            ids=tuple(R.C.valuation(sigma,t) for t in ts); H=prod(a[v] for a,v in zip(powers,ids))
            data.append((ids,extra,sigma,Fraction(p**e,H**2)))
        assert data and min(d[-1] for d in data)==prices[p]
        mins[p]=min(d[1] for d in data);opts[p]=data
    minimum=prod(mins.values());out={};allcoords=set()
    for p,ds in sorted(opts.items()):
        scan=set();trials=0
        for ids,extra,sigma,w in ds:
            # Exterior q appears in only this one emitter. The ordinary
            # normalization is charged with w, replacing p's generic minimum.
            cap=min(B//(X*D*parity*(minimum//mins[p])*extra),sigma)
            if cap<5:continue
            rhs=Fraction(B)*prices[p]/(raw*w)
            for j,v in product(range(gaps[0]-ids[0]+1),range(gaps[2]-ids[2]+1)):
                fixed=powers[0][j]*powers[2][v]
                top=bisect_right(powers[1],(cap+1)//(2*fixed),0,gaps[1]-ids[1]+1)
                for u in range(top):
                    M=fixed*powers[1][u];q0=max(5,2*M-1)
                    hi=min(cap,int(rhs*M*M))
                    if q0>hi:continue
                    scan.add((j,u,v));trials+=1
        out[p]={'shape_trials':trials,'remaining':sorted(scan)}
        allcoords|=scan
    return {'gaps':gaps,'named_owners':len(owners),'by_emitter':out,'linear_named_exterior_open':sorted(allcoords)}

if __name__=='__main__':
    assert __debug__
    z=compute(); assert not z['linear_named_exterior_open']
    print(json.dumps(z),flush=True)
