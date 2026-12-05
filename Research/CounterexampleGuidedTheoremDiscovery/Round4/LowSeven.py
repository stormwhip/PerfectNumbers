"""Cold exact absence and return cuts for the two low (7,24) firsts."""
import argparse
from functools import cache
from heapq import heapify, heappop, heappush
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Round2'))
from Batch7ScalingReplay import B, C, Q, PrimeRegistry, child_domain, domain

PIVOTS = {2: 4272842480606632570224757,
          4: 191484985315002507059575003306297215866032107812407901}
MAX_LEN = 5031
DROPPED = {2: [], 4: [1, 5, 9, 13, 21]}
OLD_TAIL = {2: 96, 4: 44}
F2_FIVE_ABSENT = [2, 5, 14, 20, 29, 32, 38, 41]
F2_RETURN_CLOSED = [33, 37, 41, 45]


def sig(p, h):
    return (p**(h+1)-1)//(p-1)


def val(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def over_two(rows):
    return prod(sig(p, h) for p, h in rows) > 2*prod(p**h for p, h in rows)


def establish():
    assert __debug__ and 3**MAX_LEN > B
    assert set(PIVOTS) <= set(domain()[0])
    inherited = HERE.parents[1] / 'Dec04Frontier2400/Root724/Forest74.json'
    book = json.loads(inherited.read_bytes())['ecpp']
    assert all(PrimeRegistry({str(p): book[str(p)]})(p) for p in PIVOTS.values())
    assert C.pc.prime64(229)
    assert sig(Q, 2) == 229*PIVOTS[2] and sig(Q, 4) == 5*PIVOTS[4]
    assert sig(7, 24) == 2551*2801*Q
    assert 3 % 4 == 3 and over_two([(3, 2), (5, 1), (7, 24)])
    assert all(p % 3 == 2 for p in (5, 2801, PIVOTS[4]))


def prime_factors(n):
    out = []
    for p in range(2, n+1):
        if p*p > n:
            break
        if n % p == 0:
            out.append(p)
            while n % p == 0:
                n //= p
    if n > 1:
        out.append(n)
    return out


@cache
def roots(q, d, k):
    if k > 1:
        mod = q**(k-1)
        return tuple(r + mod*((-(pow(r, d, mod*q)-1)//mod)*pow(d*pow(r, d-1, q),-1,q) % q)
                     for r in roots(q,d,k-1))
    factors = prime_factors(d)
    for base in range(2, q):
        g = pow(base, (q-1)//d, q)
        if all(pow(g, d//p, q) != 1 for p in factors):
            return tuple(pow(g,j,q) for j in range(1,d) if gcd(d,j) == 1)
    raise ValueError('failed to find exact order')


def allowed(r, d, bans):
    # If d divides the true length, sigma(r^(d-1)) divides the true sigma.
    # Direct summation handles r=1 in the small banned fields as well.
    return all((d if r%p == 1 else (pow(r,d,p)-1)) % p for p in bans)


@cache
def least(q, d, k, bans, excluded, filtered):
    mod = q**k
    ans = None
    for r in roots(q,d,k):
        # Odd length means even exponent. For even d we price an Euler row.
        m = 2 if d%2 else 4
        r += mod*((1-r)*pow(mod,-1,m) % m)
        step = mod*m
        # With odd banned primes distinct from q, each constraint is periodic
        # in n here, and residue r=0 mod each ban always survives that ban.
        while ans is None or r < ans:
            if r not in excluded and (not filtered or (allowed(r,d,bans)
                    and (r >= 2**64 or C.pc.prime64(r)))):
                ans = r
                break
            r += step
    return ans


def returned(rows, q, bans, filtered):
    """Price exact quota at q by relaxed source partitions; no factor discovery."""
    X = prod(p**h for p,h in rows)
    S = prod(sig(p,h) for p,h in rows)
    has_euler = any(h%2 for p,h in rows)
    O = S//(2 if has_euler else 1)
    debts = {p:h-val(O,p) for p,h in rows}
    D = O//gcd(O,X)
    assert q > MAX_LEN and debts[q] >= 0
    quota = debts[q]
    excl = tuple(sorted({1, *bans, *(p for p,h in rows)}))
    # No sharing credit: same source may be used repeatedly in the relaxation.
    ordinary_in, euler_in, ordinary_out, euler_out = ({} for _ in range(4))
    overlap = set()
    choices = []
    for d in range(2, MAX_LEN+1):
        if (q-1)%d or d%4 == 0 or (has_euler and d%2 == 0):
            continue
        phi = len(roots(q,d,1))
        inp, out = (ordinary_in,ordinary_out) if d%2 else (euler_in,euler_out)
        for k in range(1, quota+1):
            r = least(q,d,k,bans,excl,filtered)
            cost = r**(d-1)
            if X*cost > B:
                break
            # A missing small prime debt may divide this component when its
            # actual order divides d (or via the base=1 index exception).
            overlap.update(p for p in debts if p != q and (gcd(d,p-1)>1 or d%p==0))
            den = q**k * (2 if d%2 == 0 else 1)
            cofactor = ((r-1)**phi + den-1)//den
            inp[k] = min(inp.get(k,B+1),cost)
            out[k] = min(out.get(k,B+1),cofactor)
            choices.append([d,k,r])

    def partition(ordinary,euler):
        dp = [1]+[B+1]*quota
        for k in range(1,quota+1):
            dp[k] = min([B+1]+[dp[k-i]*ordinary[i] for i in ordinary if i<=k])
        return min([dp[quota]]+[dp[quota-i]*euler[i] for i in euler])

    vi, vo = partition(ordinary_in,euler_in), partition(ordinary_out,euler_out)
    strip = prod(p**debts[p] for p in overlap)
    # The unstripped output has already been counted in X; D covers fixed
    # outputs only, so multiply remaining output after deleting named credits.
    lo = B+1 if vi == B+1 else max(X*vi,X*D,X*D*vo//strip)
    return {'closed': lo > B, 'floor':len(str(lo))-1, 'quota':quota,
            'options':len(choices), 'orders':sorted({d for d,k,r in choices}),
            'input_floor':None if vi==B+1 else len(str(X*vi))-1,
            'output_floor':None if vi==B+1 else len(str(X*D*vo//strip))-1}


def distinct_return(rows, q, bans):
    """Distinct-base source relaxation for one target; preserve Euler capacity."""
    X = prod(p**h for p,h in rows)
    O = prod(sig(p,h) for p,h in rows)
    fixed_euler = any(h%2 for p,h in rows)
    need = dict(rows)[q] - val(O,q)
    assert q > MAX_LEN and need >= 0
    if not need:
        return {'closed':False,'quota':0,'bases':0,'options':0,'input_floor':len(str(X))-1}
    excluded = {1, *bans, *(p for p,h in rows)}
    cand = {}
    options = 0
    for d in range(2, MAX_LEN+1):
        if (q-1)%d or d%4 == 0 or (fixed_euler and d%2 == 0):
            continue
        m = 2 if d%2 else 4
        for k in range(1,need+1):
            # Keep the need cheapest permitted bases in this (d,k) class.
            # At most need-1 other positive-return rows can already occupy
            # bases, so any omitted chosen base can be replaced at no cost.
            mod = q**k
            terms = [r+mod*((1-r)*pow(mod,-1,m)%m) for r in roots(q,d,k)]
            heapify(terms)
            remaining = need
            while remaining and terms:
                r = heappop(terms)
                cost = r**(d-1)
                if X*cost > B:
                    break
                heappush(terms,r+mod*m)
                if r in excluded or not allowed(r,d,bans) or (r < 2**64 and not C.pc.prime64(r)):
                    continue
                cand.setdefault(r, {})[k,d%2] = min(cand.get(r,{}).get((k,d%2),B+1),cost)
                options += 1
                remaining -= 1
            if remaining == need:
                break
    # States (unused/elected Euler source, exact paid quota).
    dp = {(0,0): 1}
    for opts in cand.values():
        ndp = dict(dp)
        for (u,j),paid in dp.items():
            for (k,odd),cost in opts.items():
                st = (u+1-odd,j+k)
                if st[0]<=1 and st[1]<=need and paid*cost<=B//X:
                    ndp[st] = min(ndp.get(st,B+1),paid*cost)
        dp = ndp
    lower = min(dp.get((0,need),B+1),dp.get((1,need),B+1))
    return {'closed':X*lower>B, 'quota':need, 'bases':len(cand), 'options':options,
            'input_floor':None if lower>B else len(str(X*lower))-1}


def replay(returns=False, distinct=False):
    establish()
    out = {}
    for f,p in PIVOTS.items():
        pre = [(7,24),(Q,f)]
        bans = (19,3) if f == 4 else (19,)
        old, tail = child_domain(pre,(19,),p)
        live, new_tail = child_domain(pre,bans,p)
        dropped = sorted(map(int,old.keys()-live.keys()))
        assert tail == new_tail == OLD_TAIL[f] and dropped == DROPPED[f]
        out[f] = {'pivot':p,'bare_tail':tail,'old':[int(g) for g in old],
                  'absence_closed':dropped,'after_absence':[int(g) for g in live]}
        if f == 2:
            ample = [(3,2),(11,2),(17,2),(31,2)]
            assert all(C.pc.prime64(r) for r,h in ample)
            assert '29' in live and [r for r,h in live['29'] if h%2]==[p]
            assert sig(p,29)%prod(r for r,h in ample)==0
            assert over_two([(7,24), *ample])
            out[f]['abundance_closed'] = [29]
        if returns:
            narrowed = []
            for g,rows in live.items():
                child_bans = bans
                if f==2 and prod(sig(q,h) for q,h in rows)%3==0:
                    child_bans = (*bans,5)
                    narrowed.append(int(g))
                out[f].setdefault('return',{})[g] = {
                    'bans':child_bans,'cuts':{str(q):[returned(rows,q,child_bans,z) for z in (False,True)] for q in (Q,p)}}
                if distinct:
                    out[f]['return'][g]['distinct'] = {str(q):distinct_return(rows,q,child_bans) for q in (Q,p)}
            assert narrowed == (F2_FIVE_ABSENT if f==2 else [])
            out[f]['five_absent'] = narrowed
            closed = [int(g) for g,data in out[f]['return'].items() if any(c[1]['closed'] for c in data['cuts'].values())]
            assert closed == (F2_RETURN_CLOSED if f==2 else [])
            out[f]['return_closed'] = closed
            if distinct:
                out[f]['distinct_closed'] = [int(g) for g,data in out[f]['return'].items() if any(c['closed'] for c in data['distinct'].values())]
                assert out[f]['distinct_closed'] == closed
            excluded = sorted({*dropped,*closed,*out[f].get('abundance_closed',[])})
            assert excluded == ({2:[29,33,37,41,45],4:DROPPED[4]}[f])
            out[f]['closed'] = excluded
            out[f]['open'] = sorted(set(map(int,old))-set(excluded))
    return out


def summary():
    """Recompute the exact split and return its verified closed/open partition."""
    return {f:{k:v for k,v in x.items() if k!='return'} for f,x in replay(True).items()}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--returns',action='store_true')
    p.add_argument('--summary',action='store_true')
    p.add_argument('--distinct',action='store_true',help='also run the slower distinct-base control')
    a = p.parse_args()
    if a.summary and not a.distinct:
        out = summary()
    else:
        out = replay(a.returns or a.distinct,a.distinct)
        if a.summary:
            out = {f:{k:v for k,v in x.items() if k!='return'} for f,x in out.items()}
    print(json.dumps(out,indent=2))
