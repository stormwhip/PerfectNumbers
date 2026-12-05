"""Exact named-output return cuts for x2. No external runtime dependencies."""
import argparse
import json
from math import gcd, prod
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROUND2 = HERE.parent / 'Round2'
CORE = run_path(str(ROUND2 / 'X2Replay.py'))
B, ROWS, P, Q, W, sigma, val, prime = (
    CORE[k] for k in ('B', 'ROWS', 'P', 'Q', 'W', 'sigma', 'val', 'prime'))
BANS = (5, 7)
MAX_COUNT = 5031
OWNER = 36079829281


def factor_small(n):
    factors = {}
    p = 2
    while p*p <= n:
        if n % p == 0:
            factors[p] = val(n, p)
            n //= p**factors[p]
        p = 3 if p == 2 else p+2
    if n > 1:
        factors[n] = 1
    return factors


def order_roots(q, d):
    """All roots of exact order d in the field with q elements."""
    assert (q-1) % d == 0 and q > d
    factors = factor_small(d)
    for a in range(2, q):
        g = pow(a, (q-1)//d, q)
        if all(pow(g, d//p, q) != 1 for p in factors):
            break
    else:
        raise ArithmeticError('missing order generator')
    roots = [pow(g, j, q) for j in range(1, d) if gcd(j, d) == 1]
    phi = prod((p-1)*p**(e-1) for p,e in factors.items())
    assert len(roots) == len(set(roots)) == phi
    assert all(pow(r, d, q) == 1 for r in roots)
    return roots


def lift(roots, q, d, mod):
    """Unique Hensel lifts of all exact-order classes to mod*q."""
    new = []
    for r in roots:
        a = pow(r, d, mod*q)-1
        assert a % mod == 0
        s = r + ((-a//mod)*pow(d*pow(r, d-1, q), -1, q) % q)*mod
        assert pow(s, d, mod*q) == 1 and s % mod == r
        new.append(s)
    return new


def least(roots, mod, excluded, euler=False):
    candidates = []
    for s in roots:
        t = s if s % 2 else s+mod
        while t in excluded or (euler and t%4 != 1):
            t += 2*mod
        candidates.append(t)
    return min(candidates)


def state(rows):
    X = prod(p**e for p,e in rows.items())
    S = prod(sigma(p, e) for p,e in rows.items())
    fixed_euler = any(e%2 for e in rows.values())
    assert S % 4 == (2 if fixed_euler else 1)
    O = S//2 if fixed_euler else S
    D = O//gcd(X, O)
    needs = {p: e-val(O, p) for p,e in rows.items()}
    return X, O, D, needs


def return_bound(rows, q, paired=None, absent=()):
    """Partition return to q; CRT conditions on the same block's paired valuation."""
    X, O, D, needs = state(rows)
    if X*D > B or min(needs.values()) < 0 or any(O % p == 0 for p in (*BANS,*absent)):
        return {'closed': True, 'reason': 'fixed_rows'}
    quota = needs[q]
    assert quota > 0 and q > MAX_COUNT
    assert paired is None or (paired > MAX_COUNT and paired != q and paired in rows)
    excluded = {1, *BANS, *rows, *absent}
    options = {}
    euler_options = {}
    allow_euler = not any(e%2 for e in rows.values())
    overlap = set()
    for d in range(2, MAX_COUNT+1):
        if d%2 == 0 and (not allow_euler or d%4 == 0):
            continue
        if (q-1) % d:
            continue
        roots = order_roots(q, d)
        phi = len(roots)
        overlap.update(p for p in needs if p not in (q, paired) and (gcd(d, p-1) > 1 or d%p == 0))
        proots = []
        if paired is not None and needs[paired] and (paired-1) % d == 0:
            proots = order_roots(paired, d)
        for k in range(1, quota+1):
            mod = q**k
            low = least(roots, mod, excluded, d%2 == 0)
            if X*low**(d-1) > B:
                break
            candidate = None
            proots_at_j = proots
            for j in range(1+needs[paired] if proots else 1):
                den = mod
                if j:
                    pmod = paired**j
                    inv = pow(mod, -1, pmod)
                    den *= pmod
                    low = least([a+mod*((b-a)*inv % pmod) for a in roots for b in proots_at_j],
                                den, excluded, d%2 == 0)
                    if X*low**(d-1) > B:
                        break
                    proots_at_j = lift(proots_at_j, paired, d, pmod)
                # Each conjugate pair of primitive dth roots contributes a
                # factor bigger than (low-1)^2 to Phi_d(low).
                c = ((low-1)**phi+den-1)//den
                choice = (c, d, j, low)
                if candidate is None or choice < candidate:
                    candidate = choice
            table = euler_options if d%2 == 0 else options
            table.setdefault(k, []).append(candidate)
            roots = lift(roots, q, d, mod)
    dp = [1]+[B+1]*quota
    for k in range(1, quota+1):
        dp[k] = min([B+1]+[dp[k-i]*min(xs)[0] for i,xs in options.items() if i <= k])
    cost = min([dp[-1]]+[dp[quota-i]*min(xs)[0] for i,xs in euler_options.items()])
    strip = prod(p**needs[p] for p in overlap)
    # The artificial B+1 partition sentinel is not itself an output product.
    floor = X*D*cost//strip if cost <= B else B+1
    return {'closed': floor > B, 'reason': 'output_partition', 'lower_bits': floor.bit_length(),
            'quota': quota, 'quota_strip': str(strip),
            'options': {str(k): [[d,j,str(r),c.bit_length()] for c,d,j,r in op]
                        for k,op in options.items()}}


def split_owner(rows, paired):
    X, _, D, _ = state(rows)
    assert prime(OWNER) and OWNER not in rows and D % OWNER == 0
    c = val(D, OWNER)
    heights = []
    for h in range(c+c%2, MAX_COUNT, 2):
        if X*D*OWNER**(h-c) > B:
            break
        result = return_bound({**rows, OWNER: h}, W, paired)
        heights.append({'height': h, 'cut': result})
    return {'owner': OWNER, 'first_unaffordable_even': h,
            'closed': all(x['cut']['closed'] for x in heights), 'branches': heights}


def other_q_heights():
    """Reproduce the Q=4 cut and extend Q>=6 monotonically to its whole tail."""
    orders = (67, 83, 157)
    assert all(prime(p) for p in (Q, *orders))
    assert Q-1 == 128*prod(orders) and 67*83 > MAX_COUNT and Q > MAX_COUNT
    assert all(p != d and (p-1)%d for p in ROWS if p != Q for d in orders)
    minima = {}
    for d in orders:
        roots, k, mod = order_roots(Q, d), 1, Q
        while True:
            r = least(roots, mod, {1})
            minima[d,k] = r
            if r**(d-1) > B:
                break
            assert r**(d-1) >= 2**(1328*k)
            roots, k, mod = lift(roots, Q, d, mod), k+1, mod*Q
        assert k == {67:5,83:4,157:3}[d]
    X4, O4, D4, _ = state({**ROWS, Q:4})
    assert val(O4, Q) == 1
    a,b,c = sorted(r if r%2 else r+Q for r in order_roots(Q, 67))[:3]
    assert c < 2*Q and all(minima[d,1]**(d-1) >= c**66 for d in (83,157))
    assert all(minima[d,k]**(d-1) >= minima[67,k]**66 for d in (83,157) for k in (2,3))
    cases = ((a*b*c)**66, (minima[67,2]*a)**66, minima[67,3]**66)
    assert all(X4*D4*n > B*Q**3 for n in cases)
    X6, O6, _, _ = state({**ROWS,Q:6})
    assert val(O6,Q) == 1 and X6*2**(1328*5) > B
    return {'height_4_lower_bits': [(X4*D4*n//Q**3).bit_length() for n in cases],
            'height_6_and_above_input_floor_bits_at_6': (X6*2**(1328*5)).bit_length()}


def replay():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    assert 3**MAX_COUNT > B and P%4 == 1 and P+1 == 2*41*Q
    assert [p for p,e in ROWS.items() if e%2] == [P]
    nested_path = ROUND2/'X2NestedReceipt.json'
    nested = run_path(str(ROUND2/'X2Nested.py'))['replay']()
    assert nested == json.loads(nested_path.read_bytes())
    assert nested['scope'] == [2,6,2,719850697,2,P,1,Q,2] and nested['bans'] == list(BANS)
    assert len(nested['remaining']) == 9 and all(e == 66 for _,e in nested['remaining'])
    branches = []
    for r,e in nested['remaining']:
        assert prime(r) and r not in ROWS
        rows = {**ROWS,r:e}
        if r in (1151159,109173377):
            cut = return_bound(rows,r)
        else:
            cut = return_bound(rows,W,r)
            if not cut['closed']:
                cut = split_owner(rows,r)
        branches.append({'source': [r,e], 'cut': cut})
    tail = other_q_heights()
    closed = all(x['cut']['closed'] for x in branches)
    return {'scope': nested['scope'], 'branches': branches, 'other_q_heights': tail,
            'q_height_2_closed': closed, 'p_height_1_closed': closed}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = replay()
    serialized = (json.dumps(data, indent=2, sort_keys=True)+'\n').encode('ascii')
    receipt = HERE/'X2ReturnReceipt.json'
    if args.write:
        receipt.write_bytes(serialized)
    if args.check:
        assert serialized == receipt.read_bytes()
    print(json.dumps({key: value for key,value in data.items() if key != 'branches'}, sort_keys=True))
