"""Verified per-order Hensel return envelopes for exterior source columns.

Uses prime targets already certified by State. Residues are exact; for deeper
levels not explicitly lifted, a degree bound always remains available.
"""
from functools import cache
from math import gcd, isqrt
from Pricing import HENSEL_STEPS, S, ceildiv, logn, trialprime

RATE_SCALE = 2**20
UNIT = RATE_SCALE*S


def divisors(n):
    small = [d for d in range(1,isqrt(n)+1) if n%d==0]
    return small + [n//d for d in small if d*d != n]


def prime_divisors(n):
    return [d for d in divisors(n) if trialprime(d)]


@cache
def roots_at(t,d):
    """Use a generator whose full order is proved via factors of t−1."""
    primes = prime_divisors(t-1)
    g = next(a for a in range(2,t) if all(pow(a,(t-1)//q,t)!=1 for q in primes))
    return tuple(pow(g,(t-1)//d*i,t) for i in range(1,d) if gcd(d,i)==1)


@cache
def smallest_root(t,d,k,lower,explicit,bad,euler):
    """Smallest candidate of order d and primitive depth >= k.

    Only positivity, parity/congruence and exclusion of known bases are
    imposed; treating composite reps as eligible only weakens the bound.
    """
    modulus = t
    roots = roots_at(t,d)
    for _ in range(1,k):
        nxt = modulus*t
        roots = tuple(u + modulus*((-(pow(u,d,nxt)-1)//modulus)*pow((d*pow(u,d-1,t))%t,-1,t)%t)
                      for u in roots)
        modulus = nxt
    step = 4 if euler else 2
    out = None
    for u in roots:
        for _ in range(step):
            if (u%4==1 if euler else u%2==1):
                break
            u += modulus
        m = modulus*step
        if u < lower:
            u += (lower-u+m-1)//m*m
        while u in explicit or u in bad:
            u += m
        out = u if out is None else min(out,u)
    return out


def exact_ordinary_exponent_bound(t,d,k):
    # t^k | r^d−1 implies r^d > t^k, independently of Nielsen.
    return (k*logn(t)[0])//d


@cache
def target_groups(t,E,lower,explicit,bad):
    n = E+1
    v = 0
    while n%t==0:
        n//=t
        v+=1
    floor = logn(lower)[0]
    # t must be prime and different from any exterior base; order-one
    # supply is precisely v. It is never assigned a primitive price.
    groups = {(v,floor)}
    ds = tuple(d for d in divisors(gcd(t-1,E+1)) if d>1)
    if not ds:
        return tuple(groups), 0
    # For E=1 the only productive order is 2, and t^k divides r+1.
    # For higher rows the degree fallback always applies.
    for d in ds:
        for k in range(1,HENSEL_STEPS+1):
            r = smallest_root(t,d,k,lower,explicit,bad,bool(E%2))
            lr = max(floor,logn(r)[0],exact_ordinary_exponent_bound(t,d,k))
            if t < 10000 and t != 7 and E>=2:
                lr = max(lr,(k-2)*logn(t)[0])
            groups.add((k+v,lr))
    # The high column still needs a bound uniform in k, rather than
    # treating the largest actually lifted depth as a finite maximum.
    return tuple(sorted(groups)), max(ds)


def valuation_index(n,t):
    z = 0
    while n%t==0:
        n//=t
        z+=1
    return z


def deep_bound(t,d,E):
    """If k>=K, z/log(r) <= max endpoint limit; logs measured in 1/S."""
    K = HENSEL_STEPS+1
    v = valuation_index(E+1,t)
    lr = logn(t)[0]
    # (k+v)/k decreases for k>=K. The degree method never requires
    # Nielsen, not even for the Euler tail or a large target.
    bound = ceildiv((K+v)*d*UNIT,K*lr)
    if E==1:
        # t^k−1 >= t^(k−1), so z/log r <= K/((K−1)*log t).
        bound = min(bound,ceildiv(K*UNIT,(K-1)*lr))
    if t<10000 and t!=7 and E>=2:
        # Ordinary E>=2 or Euler E>=5; cutoff verified against bound B.
        bound = min(bound,ceildiv((K+v)*UNIT,(K-2)*lr))
    return bound


def target_rate(state,t,E):
    explicit = state.V | frozenset(state.fixed)
    choices,d = target_groups(t,E,state.lmin,explicit,state.bad)
    best = max(ceildiv(z*UNIT,lr) for z,lr in choices)
    return max(best,deep_bound(t,d,E)) if d else best


def exterior_rate(state,strengths,E):
    """Combined exact safe upper bounding rate, not independent mass product."""
    return ceildiv(sum(w*target_rate(state,t,E) for t,w in strengths),RATE_SCALE)
