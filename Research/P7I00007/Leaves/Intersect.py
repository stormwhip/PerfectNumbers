"""Exact integer leaf/window intersection; no V22 arithmetic imports."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
import json
from math import gcd, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
P, T, B = 4534166740403, 1657512883366138664291, 10**2400
D0 = 419*((P**59-1)//(P-1))
R = D0//(419*T)
W = tuple(range(51,58))
# Trial division; also used for an upper bound on the abundancy of unpaid support.
PR = [p for p in range(3,3000,2) if all(p%t for t in range(3,isqrt(p)+1,2))]

@cache
def sigma(p,e): return (p**(e+1)-1)//(p-1)

@cache
def arithmetic(rows):
    x = prod(p**e for p,e in rows)
    s = prod(sigma(p,e) for p,e in rows)
    return x,s,s//gcd(s,2*x)

def vp(n,p):
    v=0
    while n%p==0: n//=p; v+=1
    return v

@cache
def known(rows,present):
    x,s,d=arithmetic(rows)
    fixed=dict(rows)
    # R occurs once as a block originating in sigma(P^58). If some of R
    # has been absorbed in an exact row use the actual remaining gcd.
    c=gcd(d,R); u=d//c
    known=set(present)|{p for p in [*PR,T] if u%p==0}
    m=x*d; upper=F(s,x); lower=upper
    for p in sorted(known):
        assert p not in fixed and c%p!=0
        k=vp(u,p); u//=p**k
        e=max(2,k+(k%2)); m*=p**(e-k)
        upper*=F(p,p-1); lower*=F(sigma(p,e),p**e)
    # Overcounting a common divisor across blocks here is safe for an upper bound.
    for n,t in [(c,10**7),(u,3000)]:
        # Every prime factor exceeds or equals t. t^k <= n gives an independent count cap.
        k=0
        while n>=t: n//=t; k+=1
        upper*=F(t,t-1)**k
    return m, upper,lower, frozenset(known)|frozenset(fixed)

def test(rows,present,ban,i):
    x,s,d=arithmetic(rows); a=2*P**i-1
    if s%(4)==0 or any(s%p**(e+1)==0 for p,e in rows) or any(s%p==0 for p in ban):return 'conflict'
    if d//gcd(d,D0)>=a:return 'open'
    if x*d*a>B:return 'size'
    m,up,lo,knownset=known(rows,present)
    if m*a>B:return 'parity-size'
    if lo>=2:return 'abundant'
    # Greedy upper bound on the abundancy of every other prime. Each
    # remaining ordinary prime costs p^2 on top of m*q (unless in d,
    # whose abundancy has already been included in up). Allowing primes
    # of the unlabelled cofactors in the greedy sequence only weakens it.
    up*=F(a+1,a); cost=m*a
    for p in PR:
        if p in knownset or p in ban:continue
        cost*=p*p
        if cost>B:return 'road' if up<=2 else 'open'
        up*=F(p,p-1)
        if up>=2:return 'open'
    return 'open'

def classify(l):
    rows=tuple(map(tuple,l['exact'])); present=tuple(l['present']); ban=frozenset(l['ban']); x,s,d=arithmetic(rows)
    assert (7,18) in rows and (P,58) in rows and 19 in ban
    odd=[(p,e) for p,e in rows if e%2]; a=2*P**51-1
    if odd:
        (p,e),=odd;assert p<a
        return 'fixed-euler', ['fixed-euler']*7
    assert d//gcd(d,D0)<a
    if x*d*a>B:return 'base-size',['base-size']*7
    results=[]
    for i in W:
        kind=test(rows,present,ban,i)
        if kind=='open' and 3 in present:
            # Enumerate ALL possible ordinary exponents, including the high tail
            # through its exact first size violation (not just e=2 and 4).
            pa=tuple(p for p in present if p!=3); m=x*(d//3**vp(d,3))*(2*P**i-1)
            for e in range(max(2,2*((vp(d,3)+1)//2)),10000,2):
                if m*3**e>B:kind='split3';break
                if test(rows+((3,e),),pa,ban,i)=='open':break
            else:raise AssertionError('no size tail')
        results.append(kind)
    return 'baseline-open',results

def build(data):
    assert __debug__ and R*419*T==D0 and R%T and R%2 and R%59
    # Every prime factor of R has multiplicative order 59, hence 1 mod 118.
    assert all(R%(118*k+1) for k in range(1,(10**7-1)//118+1))
    entries=[]; base=Counter();counts=[Counter() for _ in W]
    for idx,l in enumerate(data['leaves']):
        assert idx==l['index']; initial,results=classify(l);base[initial]+=1
        for c,r in zip(counts,results):c[r]+=1
        entries.append(dict(index=idx,line=l['line'],baseline=initial,windows=results))
    assert base=={'fixed-euler':246,'base-size':269,'baseline-open':152}
    return dict(baseline=base,window_indices=W,window_counts=counts,open_leaves=[e['index'] for e in entries if 'open' in e['windows']],entries=entries)

if __name__=='__main__':
    result=build(json.loads((HERE/'OpenLeaves.json').read_text()))
    (HERE/'Intersection.json').write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='ascii')
    print(result['baseline'],result['window_counts'],len(result['open_leaves']))
