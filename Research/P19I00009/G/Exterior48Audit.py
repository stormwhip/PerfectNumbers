"""Cross-check C's exterior-linear input windows, regenerating endpoint inequalities.

The source owner price is shared; this script independently binds exact scopes,
canonical supports, allocation residues, and the native confinement lower bounds.
"""
from fractions import Fraction
from itertools import product
import json
from math import gcd, isqrt, prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Rebuild import B, Q, T, arithmetic, sigma, vp


def main(path):
    assert __debug__
    sys.path.insert(0,str(path))
    import Exterior48 as C
    from Linear import cost, O
    t=Q[18]
    rows={19:30,T:18,t:48}
    X,S,D,live=arithmetic(tuple(rows.items()))
    assert live and all(O.owner_registry()(p) for p in rows)
    blocks=[sigma(p,e) for p,e in rows.items()]
    assert S==prod(blocks) and gcd(T*t,D)==1
    named=list(map(int,json.loads((path/'LinearOwners.json').read_bytes())['48']))
    assert all(O.owner_registry()(p) and D%p==0 for p in named)
    raw, _, ordinary, _, _=cost(rows,(T,t),named,details=True)
    g, k = rows[T]-vp(S,T), rows[t]-vp(S,t)
    assert (g,k)==(17,47)
    Y=T**g*t**k
    top=max([1,*ordinary.values()])
    paid=X*D*prod(p for p in ordinary if vp(D,p)%2)
    # A predictor m is permitted iff all three independent size inequalities
    # hold as integer/rational comparisons. A necessary congruence is m odd.
    expect=[]
    maxblock=max(blocks)
    maxoverlap=max(gcd(a,b) for i,a in enumerate(blocks) for b in blocks[i+1:])
    counts=dict(confined=0,windows=0)
    for j,v in product(range(g+1),range(k+1)):
        M=T**j*t**v
        def feasible(m):
            q=2*M*m-1
            return (q>=3 and q*paid<=B and q*raw<=B*M*M and
                    2*q*q*raw<=3*B*M*Y*top)
        a=1 if M>1 else 3
        while gcd(a,T*t)>1:
            a+=2
        if not feasible(a):
            continue
        # Independently search the last odd multiplier by inequalities,
        # then skip the factors disallowed by exact T,t valuations.
        hi=1+(B//paid+1)//(2*M)
        low=(a-1)//2
        while low+1<hi:
            mid=(low+hi)//2
            if feasible(2*mid+1):
                low=mid
            else:
                hi=mid
        b=2*low+1
        while gcd(b,T*t)>1:
            b-=2
        assert b>=a and feasible(b)
        assert all(gcd(u,T*t)>1 or not feasible(u) for u in range(b+2,2*hi+2,2))
        expect.append([j,v,str(a),str(b)])
        q0=2*M*a-1
        if b-a<=400000:
            counts['windows']+=1
            counts['confined']+=bool(2*X*D*q0*q0>=3*B and q0*q0>maxblock and q0>maxoverlap)
    got=C.bounds()
    assert expect==got['windows'] and len(expect)==204
    assert 10**349<int(got['qlo'])<=int(got['qhi'])<10**512
    print(json.dumps({'all_windows':len(expect),'native_width_400000':counts}))


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
