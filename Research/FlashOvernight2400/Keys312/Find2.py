"""Targeted new-root harvest on the open (h,e) coordinates.

For a coordinate, the unresolved part of the forced output sigma(p^e) factors only
through cyclotomic values Phi_m(p), m | e+1, m > 2; every prime factor r of
Phi_m(p) is 1 mod m (or r = m).  We therefore trial-divide the unresolved cofactor
along the arithmetic progression r = 1 mod lcm(2,e+1) with a segmented sieve, then
run a bounded Brent rho on what is left.  A prime r whose multiplicity in the forced
product D is odd must be completed by the unknown factor unless it can be the single
Euler prime; this multiplies the recorded lower bound by r (one coupon).

Discovery side only: every emitted label is re-proved at acceptance time.
"""
import json
import sys
import time
from math import gcd, isqrt, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Core312 as K


def MR(n):
    if n < 2:
        return False
    if n < 2 ** 64:
        return K.prime64(n)
    return None


def sieve_primes(n):
    return K.primes_upto(n)


def ap_candidates(mod, limit):
    """All k with r = mod*k+1 <= limit, sieved for compositeness (r not divisible by p<=sqrt)."""
    Kk = (limit - 1) // mod
    if Kk < 1:
        return []
    a = bytearray(b'\1') * (Kk + 1)
    a[0] = 0
    for p in sieve_primes(isqrt(limit) + 1):
        if mod % p == 0:
            continue
        inv = pow(mod % p, -1, p)          # mod*k = -1 mod p
        k0 = ((-inv) % p) or p             # k >= 1 congruence
        if k0 <= Kk:
            start = k0
            cnt = (Kk - start) // p + 1
            a[start::p] = bytes(cnt)
    return [mod * k + 1 for k in range(1, Kk + 1) if a[k]]


def brent(n, budget):
    """Brent rho restricted to iteration budget; returns a nontrivial factor or None."""
    if n % 2 == 0:
        return 2
    y, c, m = 2, 1, 128
    g = r = q = 1
    it = 0
    while g == 1 and it < budget:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += m
            it += m
        r *= 2
        if it > budget:
            break
    if g == n:
        while it < budget:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
            it += 1
            if g > 1:
                break
    return None if g in (1, n) else g


def strip_small(n, bound):
    """Remove all prime factors <= bound (full multiplicity). Returns (factors, rest)."""
    ps = sieve_primes(bound)
    f = {}
    for q in ps:
        if q * q > n:
            break
        if n % q == 0:
            k = K.val(n, q)
            f[q] = k
            n //= q ** k
    if n > 1 and n < 2 ** 64 and K.prime64(n):
        f[n] = 1
        n = 1
    return f, n


BUDGETK = 4_000_000


def factor_ap(a_res, e, limit, budget_k=None):
    budget_k = budget_k or BUDGETK
    """Find new prime factors of a_res; AP mod lcm(2,e+1) up to limit, plus bounded rho."""
    found = {}
    m = e + 1
    mod = m if m % 2 == 0 else 2 * m
    lim = min(limit, mod * budget_k + 1)
    for r in ap_candidates(mod, lim):
        if a_res % r == 0:
            found[r] = K.val(a_res, r)
    rest = a_res
    for r in found:
        rest //= r ** found[r]
    if rest > 1:
        t0 = time.time()
        g = brent(rest, 400_000)
        if g and 1 < g < rest:
            if MR(g):
                found[g] = K.val(a_res, g)
            else:
                for q, k in strip_small(g, 1000)[0].items():
                    found[q] = K.val(a_res, q)
    return found


def main():
    G = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
    GMIN = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    OUT = sys.argv[4] if len(sys.argv) > 4 else 'Find2'
    global BUDGETK
    BUDGETK = int(sys.argv[5]) if len(sys.argv) > 5 else BUDGETK
    fz = K.frozen_remaining()
    fac = json.loads((HERE / 'Factor312.json').read_bytes())
    targets = []
    for h in K.HS:
        if fz[h] is None:
            continue
        for e, L, D in K.candidates(h):
            if e not in fz[h]['remaining']:
                continue
            b = fac[str(h)][str(e)]['bound10']
            if GMIN < 2400 - b <= G:
                targets.append((2400 - b, h, e, L, D, b))
    targets.sort()
    print('targets', len(targets), flush=True)
    lf = open(HERE / (OUT + '.log'), 'a', encoding='utf8')
    res = {}
    for gap, h, e, L, D, bound in targets:
        t0 = time.time()
        c = K.cell(h, e, D)
        a_res = c['a_res']
        if a_res > 1:
            found = factor_ap(a_res, e, LIMIT)
        else:
            found = {}
        old = {int(q): k for q, k in fac[str(h)][str(e)]['oddfound'].items()}
        for q, k in found.items():
            if K.val(D, q) % 2:
                old[q] = k
        elig = sorted(q for q in old if q % 4 == 1 and gcd(q + 1, K.BAD) == 1)
        gain_all = sum(log(q, 10) for q in old)
        gain = gain_all - (log(elig[-1], 10) if elig else 0)
        res[f'{h}:{e}'] = {'gap': gap, 'bound': bound, 'found': {str(q): k for q, k in found.items()},
                           'odds': {str(q): k for q, k in sorted(old.items())},
                           'gain10': round(gain, 2), 'closes': bound + gain >= 2400}
        lf.write('h=%d e=%d gap=%d bound=%d found=%s odds=%s gain=%.2f close=%s sec=%.1f\n' % (
            h, e, gap, bound, {str(q): k for q, k in found.items()},
            {str(q): k for q, k in sorted(old.items())}, gain, bound + gain >= 2400,
            time.time() - t0))
        lf.flush()
        print(log.tell(), flush=True) if False else None
    (HERE / (OUT + '.json')).write_text(json.dumps(res) + '\n', encoding='utf8')
    lf.write('DONE\n')
    lf.close()
    n = sum(1 for v in res.values() if v['closes'])
    print('closable', n, 'of', len(res), flush=True)
    for k, v in sorted(res.items(), key=lambda kv: -kv[1]['gain10'])[:20]:
        print(k, 'gap', v['gap'], 'gain', v['gain10'], 'close', v['closes'], v['found'], flush=True)


if __name__ == '__main__':
    assert __debug__
    main()



