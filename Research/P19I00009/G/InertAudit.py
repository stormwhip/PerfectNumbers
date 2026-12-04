"""Independent replay for a candidate inert-Euler certificate pack (no discovery cache)."""
import json
from math import gcd, isqrt, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import A, B, Q, T, arithmetic, registry, seconds, sigma, value, vp


def rows_for(coords):
    f,h,*sub = coords
    rows = {19:30,T:f,Q[f]:h}
    if sub:
        assert (f,h)==(2,6) and 2<=len(sub)<=3
        a,e,*more = sub
        rows[A]=a
        rows[{2:719850697,16:187304926621,22:47}[a]]=e
        if more:
            assert a==16
            rows[137]=more[0]
    return rows


def independent(rows,witnesses,prime):
    assert witnesses and len(witnesses)==len(set(witnesses))
    assert all(prime(p) for p in set(rows)|set(witnesses))
    X,S,D,legal=arithmetic(tuple(sorted(rows.items())))
    if not legal:
        return True,'exact-state'
    cap=B//X
    power=1
    L=1
    while 3*power<=cap:
        L+=1
        power*=3
    assert power<=cap<3*power
    chosen=[(p,e) for p,e in rows.items() if e%2]
    fixed={r:rows[r]-vp(S,r) for r in witnesses if r in rows}
    new={r:vp(D,r) for r in witnesses if r not in rows}
    assert all(g>0 for g in fixed.values()) and all(c%2 for c in new.values())
    # Any affordable odd order has a prime divisor d <= L. Verify the exact
    # guard by testing only primes here, as opposed to every odd integer.
    for r in witnesses:
        assert r>L and all((r-1)%d for d in odd_primes(L))
    if chosen:
        return True,'fixed-euler'
    for q,e in new.items():
        if q%4!=1 or e%4!=1:
            continue
        sq=sigma(q,e)
        if any(vp(sq,r) != g for r,g in fixed.items()):
            continue
        if any(vp(sq,r)%2 != 1 for r in new if r!=q):
            continue
        if any(vp(S*sq,r)>a for r,a in rows.items()):
            continue
        if X*D*prod(r for r in new if r!=q)<=B:
            return False,'named-euler'
    m=prod(r**g for r,g in fixed.items())*prod(new)
    paid=X*D*prod(new)
    if paid>B:
        return True,'odd-topup'
    # q is 1 mod 4 and -1 mod m. The least positive representative is 2m-1,
    # but q>=3; when m=1 the first possible q is 5.
    modulus=4*m
    residue=2*m-1
    low=residue if residue>=3 else residue+modulus
    inv=pow(residue,-1,modulus)
    for p,e in rows.items():
        z=sigma(p,e)
        zq=(z*inv-1)%modulus+1
        if low*zq<=z:
            return False,'internal-euler'
    return paid*low>B,'exterior-budget'


def odd_primes(L):
    return [n for n in range(3,L+1,2) if all(n%d for d in range(3,isqrt(n)+1,2))]


def main():
    assert __debug__ and len(sys.argv)==2
    pack=value(Path(sys.argv[1])); prime=registry(pack)
    valid=seconds(prime)['seconds']; seen=set()
    for ent in pack['rows']:
        if 'scope' in ent:
            scope=tuple(ent['scope']); rows=rows_for(scope)
            assert scope[1] in valid[scope[0]]
        else:
            rr=[tuple(x) for x in ent['rows']]; rows=dict(rr)
            f=rows[T]; h=rows[Q[f]]; assert h in valid[f] and len(rr)==len(rows)
            scope=ent['name']
        assert scope not in seen
        seen.add(scope)
        ok,reason=independent(rows,list(map(int,ent['witnesses'])),prime)
        assert ok,(scope,reason)
        print(json.dumps({'coordinate':scope,'status':'strict','reason':reason}))
    assert seen


if __name__=='__main__':
    main()
