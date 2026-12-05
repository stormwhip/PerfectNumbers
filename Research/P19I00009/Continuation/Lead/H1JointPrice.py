"""Fixed Euler h1: simultaneous integer price for two exact return targets."""
from functools import cache
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

H = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(H))
from H1F18 import F, O, R, T, S, state
from H1CycloRough import components, cyclo, divisors, sieve, strip, tree
from LargeOrder import factors, lift, possible

B = 10**2400
D0 = 17
CAP = 4000000


def _proof_inputs(fixed, bans, L, weight):
    assert {p for p,e in fixed.items() if e%2} == {S} and S%4==1 and fixed[S]==1
    assert (3 in bans and 3 not in fixed) or (3 not in bans and 3 in fixed and fixed[3]>0 and fixed[3]%2==0)
    assert 1 < L <= CAP and L**4 <= T and weight in (3,4)
    assert not set(fixed) & set(bans)


def val(n, p):
    assert n > 0
    c = 0
    while n % p == 0:
        n //= p
        c += 1
    return c


@cache
def return_t(p, h):
    assert 1 < h+1 < T
    if p % T in (0, 1) or pow(p, h+1, T) != 1:
        return 0
    j = 1
    while j <= D0 and pow(p, h+1, T**(j+1)) == 1:
        j += 1
    return j


def return_3(p, h):
    assert h > 0 and h % 2 == 0
    return val(h+1, 3) if p % 3 == 1 else 0


@cache
def roots(d, j):
    z = lift(T, d, j)
    assert len(z) == sum(gcd(k, d) == 1 for k in range(1, d+1))
    assert len(z) == len(set(z))
    m = T**j
    assert all(0 < r < m and pow(r,d,m) == 1 and all(pow(r,d//q,T) != 1 for q in factors(d)) for r in z)
    return z


@cache
def possible_t_bases(cap, top):
    """Include all bases of any underpriced row with positive T return."""
    found = set()
    for d in range(3, cap.bit_length()+1, 2):
        if 3**(d-1) > cap:
            break
        if (T-1) % d:
            continue
        for j in range(1, top+1):
            rs = roots(d, j)
            if min(rs)**(d-1) > cap:
                break  # every later lift is at least its reduction here
            found.update(r for r in rs if possible(r, ()) and r**(d-1) <= cap and pow(2,r-1,r)==1)
    return frozenset(found)


def columns(p, lo, cap, fixed, gaps, bans):
    c = p**lo
    while c <= cap:
        j, a = return_t(p, lo), return_3(p, lo)
        if j <= gaps[0] and a <= gaps[1]:
            den = p-1
            zmod = lambda m: (pow(p,lo+1,m*den)-1) % (m*den) // den
            if all(zmod(q**(e+1)) for q,e in fixed.items()) and all(zmod(q) for q in bans):
                yield c, j, a
        c *= p*p
        lo += 2


@cache
def square_residues(L, cap, top):
    if (T-1) % 3:
        return frozenset()
    found = set()
    bound = isqrt(cap)
    for j in range(1, top+1):
        m = T**j
        for r in roots(3,j):
            # For h=2, a=1 implies p≡1 (mod 3). The only new
            # possibilities past the first period are p<mL.
            if r>bound:continue
            start = (1-r)*pow(m,-1,3)%3
            for k in range(start,min(L,(bound-r)//m+1),3):
                p=r+k*m
                if possible(p,()) and pow(2,p-1,p)==1:
                    found.add(p)
    return frozenset(found)


@cache
def outer_capacity():
    return B//prod(p**e for p,e in F.items())


def price(fixed, L, ps, root, bans, weight=3, extra=()):
    _proof_inputs(fixed,bans,L,weight)
    X, out, D = state(fixed)
    assert ps[0] == 2 and ps[-1] <= CAP  # provided by the complete sieve in each verifier entry
    cap = B//X
    assert cap.bit_length()+1 < T and O.owner_registry()(T)
    gaps = {p:e-val(out,p) for p,e in fixed.items()}
    assert min(gaps.values()) >= 0 and 0 <= gaps[T] <= D0
    if any(D%p==0 for p in bans):
        return {'closed':True,'reason':'absent'}
    J,A=gaps[T],gaps.get(3,0)
    support=tuple(divisors(D,root))
    assert len(extra)==len(set(extra)) and all(p>CAP and O.owner_registry()(p) and D%p==0 for p in extra)
    support+=tuple(extra)
    assert len(support)==len(set(support)) and all(p>2 and D%p==0 and p not in fixed for p in support)
    rounded={p:(lambda c:c+c%2)(val(D,p)) for p in support}
    rough=strip(D,support)
    assert gcd(rough,root[0])==1 and rough*prod(p**val(D,p) for p in support)==D
    blocks=components([strip(a,(*fixed,2,*support)) for p,h in fixed.items() for a in cyclo(p,h+1)])
    assert prod(blocks)==rough
    rough*= (CAP+1)**sum(isqrt(a)**2!=a for a in blocks)
    mass=prod(p**h for p,h in rounded.items())
    if X*mass*rough>B:
        return {'closed':True,'reason':'parity'}
    # Pure two-target price ignores the anonymous mass. Its parity-tightened
    # quantity still gives a valid upper power limit to named alternatives.
    allowed=B//(X*mass*rough)
    exact_caps={p:e for p,e in gaps.items() if p not in (T,3)}
    norm=lambda m,j,a: Fraction(m*m,T**(weight*j)*L**(4*a))
    result=Fraction(X*X*T**(weight*J)*L**(4*A))
    for p,h in rounded.items():
        opt=min((norm(*c) for c in columns(p,h,p**h*allowed,exact_caps,(J,A),bans)),default=None)
        if opt is None: return {'closed':True,'reason':'empty_owner'}
        result*=opt
    outer=outer_capacity()
    assert cap<=outer
    # A single complete superstate census is shared across the height cover.
    # Exact child caps and actual return valuations are reapplied to each column.
    exceptions=possible_t_bases(outer,D0)
    if weight==4 and A:
        exceptions |= square_residues(L,outer,D0)
    for p in exceptions - fixed.keys() - rounded.keys() - set(bans):
        rebate = min((norm(*c) for c in columns(p,2,cap,exact_caps,(J,A),bans) if c[1]),default=Fraction(1))
        result *= min(Fraction(1), rebate)
    for p in ps:
        if p>=L:break
        if p in fixed or p in rounded or p in bans or p%3!=1:continue
        # Discount for j=0: p^(3^a-1)/L^(2a) decreases until the first
        # consecutive ratio at least one. Even if the same p is already
        # among the T exceptions, multiplying both discounts is conservative.
        power=p*p; a=0
        while power < L**2:
            a+=1
            power=power**3
        result*=norm(p**(3**a-1),0,a)
    return {'closed':result>B*B,'floor_log10_lower':(len(str(result.numerator//result.denominator))-1)//2,
            'named':len(support),'t_residues':len(exceptions)}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('height',type=int,nargs='*')
    cli.add_argument('--all',action='store_true',help='run every admissible 3-height including 0')
    cli.add_argument('--cutoff',type=int,default=1601)
    cli.add_argument('--weight',type=int,choices=(3,4),default=3)
    opts=cli.parse_args()
    if not __debug__:
        cli.error('assertions required')
    from H1F18 import run
    base=run()
    assert base['scope']==[18,1]
    ps=sieve(CAP); root=tree(ps)
    for h in base['v3_open'] if opts.all else opts.height:
        assert h>=0 and h in base['v3_open']
        out=evaluate(h,base,opts.cutoff,opts.weight,ps,root)
        print(json.dumps(out,sort_keys=True),flush=True)


def evaluate(h,base,cutoff,weight,ps,root):
    assert base['scope']==[18,1] and h in base['v3_open']
    fixed = {**F,3:h} if h else F
    bans = tuple(base['conditional_bans']) if h else (3,)
    out=price(fixed,cutoff,ps,root,bans,weight)
    return {'scope':[18,1,h],'cutoff':cutoff,'weight':weight,**out}


if __name__=='__main__':
    main()
