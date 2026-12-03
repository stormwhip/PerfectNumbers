"""Recompute (31,268):f102 joint positive returns of any ordinary internal row."""
from functools import cache
import json
from math import gcd, lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'UnifiedEvening2400' / 'C'))
from Divisors import divisors

P, S = 31, 3229
X = P**268 * S**102
A = (P**269 - 1) // (30 * S)
C = (S**103 - 1) // (S - 1)
R = 10**11 + 1
B = 10**2400
CAP = (268, 101)
# In each block, close down to the weakest weighted boundary for which F*M**3 > Z.
PARAMS = ((A, 269, 10_000), (C, 103, 10_000))


def val(n, p):
    assert n != 0 and p > 1
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def sigma_valuation(p, r, a):
    if r % p == 0:
        return 0
    if r % p == 1:
        return val(a+1, p)
    d = next(d for d in range(2,p) if pow(r,d,p)==1)
    return val(r**d-1,p)+val(a+1,p) if (a+1)%d==0 else 0


def test_lte():
    for p in (3,7,13,31,43,3229):
        for r in (3,5,7,13,31,43,61,127,3229,6671113):
            for a in (1,2,4,5,6,8,9,30,61,92):
                assert sigma_valuation(p,r,a)==val((r**(a+1)-1)//(r-1),p)
    assert val(6671114,31)==0 and sigma_valuation(31,6671113,5)==1
    assert sigma_valuation(7,127,6)==sigma_valuation(43,127,6)==1
    assert val((S**103-1)//(S-1), P) == 0
    assert val((P**269-1)//30, S) == 1
    assert (P**269-1)%(30*S)==0 and gcd(A*C,X)==1 and gcd(A,C)==1
    assert P%269 != 1 and S%103 != 1
    base13, rough13 = 13**618, 2*10**9+1
    assert base13*rough13**184 <= B < base13*rough13**185
    assert 3*13 <= 185 < 3*13**2
    top13 = root(B//base13,3*13-1)
    assert 13*(top13*top13+top13+1) < 13**82


def root(n, k):
    lo, hi = 0, 1 << ((n.bit_length()+k-1)//k)
    while hi-lo > 1:
        z = (lo+hi)//2
        if z**k <= n:
            lo = z
        else:
            hi = z
    return lo if hi**k > n else hi


@cache
def lifted(p, d, k):
    if k == 1:
        return tuple(x for x in range(1, p) if pow(x, d, p) == 1
                     and all(pow(x, t, p) != 1 for t in range(1, d) if d % t == 0))
    m = p**(k-1)
    out = []
    for x in lifted(p, d, k-1):
        assert pow(x, d, m) == 1
        delta = (1 - pow(x, d, p*m)) // m
        y = x + m * (delta * pow(d*pow(x, d-1, p), -1, p) % p)
        assert pow(y, d, p*m) == 1
        out.append(y)
    return tuple(out)


def crt(a, m, b, n):
    return a + m * ((b-a) * pow(m, -1, n) % n)


def check_block(Z, ell, factor):
    assert gcd(Z, 2*ell*P*S) == 1
    # M is only the joint, primitive return. Axis-only cases are deliberately out of scope.
    def over(i, j):
        return factor * (2*ell*P**i*S**j)**3 > Z
    frontier = [(i, j) for i in range(1, CAP[0]+1) for j in range(1, CAP[1]+1)
                if over(i,j) and (i == 1 or not over(i-1,j)) and (j == 1 or not over(i,j-1))]
    assert all(not over(i,j) or any(u <= i and v <= j for u,v in frontier)
               for i in range(1,CAP[0]+1) for j in range(1,CAP[1]+1))
    # |r|>=R and N contains the fixed rows and r^(lcm(dP,dS)-1).
    # Include every odd order allowed by the size cap; order 1 is not a primitive return.
    hmax = 1
    while X*R**(hmax+1) <= B:
        hmax += 1
    orders = [[d for d in range(3,hmax+2,2) if (p-1)%d == 0] for p in (P,S)]
    assert orders == [[3,5,15],[3]]
    assert hmax+1 < S and hmax+1 < P**2
    # If 31 | h+1 and the 3229 return is positive, ord_3229(r)=3, so
    # h>=3*31-1. Combined with h+1<5*3*31, the 31-order is 1 or 3.
    assert hmax+1 < 5*3*P
    top = root(B//X, 3*P-1)
    assert X*(top+1)**(3*P-1) > B
    index_exception_bound = P*(top*top+top+1)
    assert factor*(2*ell*index_exception_bound)**3 <= Z
    stats = []
    counts = dict(empty_by_bound=0, windows=0, direct=0, hits=0)
    hits = []
    for i,j in frontier:
        m,n=P**i,S**j
        mod=2*ell*m*n
        for d in orders[0]:
            h=lcm(d,3)-1
            limit=min(Z//R, root(B//X,h))
            assert X*(limit+1)**h>B or limit==Z//R
            for x in lifted(P,d,i):
                for y in lifted(S,3,j):
                    a=crt(crt(x,m,y,n),m*n,1,2*ell)
                    lower = R + (a-R) % mod
                    if lower > limit:
                        counts['empty_by_bound']+=1
                        continue
                    if (limit-lower)//mod < 32:
                        ds = [r for r in range(lower,limit+1,mod) if Z%r==0]
                        counts['direct']+=(limit-lower)//mod+1
                    else:
                        ds = [r for r in divisors(Z,mod,a,stats=stats,fast=True,limit=limit)
                              if lower <= r <= limit]
                        counts['windows']+=1
                    for r in ds:
                        assert Z%r==0 and r%mod==a and r<=limit
                        hits.append((i,j,d,r))
    counts['hits']=len(hits)
    return dict(block=ell, factor=factor, hmax=hmax,
                index_exception_bound=str(index_exception_bound), frontier=frontier, counts=counts,
                boxes=sum(a for a,b in stats), line_values=sum(b for a,b in stats), hits=hits)


def main():
    if not __debug__:
        raise SystemExit('proof assertions must be enabled')
    test_lte()
    data=[]
    for args in PARAMS:
        one=check_block(*args)
        print(json.dumps(one),flush=True)
        assert not one['hits'],one
        data.append(one)
    path=HERE/'JointReceipt.json'
    if len(sys.argv)==3 and sys.argv[1]=='--record':
        with Path(sys.argv[2]).open('x',encoding='utf8') as fp:
            json.dump(data,fp,indent=2);fp.write('\n')
    elif not sys.argv[1:]:
        assert json.dumps(data,sort_keys=True)==json.dumps(json.loads(path.read_bytes()),sort_keys=True)
    else:
        raise SystemExit('Usage: VerifyJoint.py [--record OUTPUT]')
    print('PASS both joint primitive-return fronts')


if __name__ == '__main__':
    main()
