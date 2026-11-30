"""Certified small-factor harvest in the 582 open (h,e) coordinates.

For every open coordinate we trial-divide the *unresolved* part of the forced output
sigma(p^e) (and, for reference, the unfactored block Z of A=3*Phi_{h+1}(331)) by all
primes in (SMALL, 10^6].  A prime r whose multiplicity in the forced product D is odd
must be completed by the unknown factor H unless it is the single Euler prime; this
multiplies the recorded lower bound by r (or keeps one Euler coupon).

Output: Factor312.json  (per-coordinate gains)  -- discovery side.
"""
import json
import sys
from pathlib import Path
from math import gcd, isqrt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Core312 as K

TRIAL = 10 ** 6


def dg(n):
    return len(str(n)) - 1


def small_prime_product():
    ps = [q for q in K.primes_upto(TRIAL) if q > K.SMALL]
    P = 1
    for q in ps:
        P *= q
    return ps, P


def main():
    ps, P = small_prime_product()
    print('trial primes', len(ps), 'product digits', dg(P), flush=True)
    fz = K.frozen_remaining()
    out = {}
    for h in K.HS:
        if fz[h] is None:
            continue
        A, Z, rs = K.rough(h)
        rem = fz[h]['remaining']
        dom = K.candidates(h)
        rec = {}
        for e, L, D in dom:
            if e not in rem:
                continue
            c = K.cell(h, e, D)
            y = c['y']
            a_res = c['a_res']
            found = {}
            # harvest small factors of the unresolved output
            g = gcd(a_res, P)
            u = g
            for q in ps:
                if q * q > u:
                    break
                if u % q == 0:
                    k = K.val(a_res, q)
                    found[q] = k
                    u //= q ** k
            if u > 1 and u < 2 ** 64 and K.prime64(u):
                found[u] = K.val(a_res, u)
            # reference: factors of Z in the same window (frozen lemma says none <=1e8)
            zfound = {}
            if Z > 1:
                gz = gcd(Z, P)
                for q in ps:
                    if q * q > gz:
                        break
                    if gz % q == 0:
                        zfound[q] = K.val(Z, q)
                        gz //= q ** K.val(Z, q)
                if gz > 1 and gz < 2 ** 64 and K.prime64(gz):
                    zfound[gz] = K.val(Z, gz)
            gain = {}
            for q, k in found.items():
                if K.val(D, q) % 2:
                    gain[q] = k
            rec[e] = {'bound10': c['bound10'], 'h0dig': dg(c['h0']),
                      'emdig': max(dg(c['em']), dg(c['emc'])),
                      'aresdig': dg(a_res), 'found': found, 'oddfound': gain,
                      'zfound': zfound, 'qex': c['qex']}
        out[h] = rec
        nf = sum(1 for r in rec.values() if r['oddfound'])
        print(f'h={h} open={len(rec)} with_odd_new_factor={nf}', flush=True)
        for e, r in sorted(rec.items()):
            if r['oddfound']:
                print('   e=%d bound=%d gap=%d oddfound=%s' %
                      (e, r['bound10'], 2400 - r['bound10'],
                       {str(q): k for q, k in sorted(r['oddfound'].items())}), flush=True)
    (HERE / 'Factor312.json').write_text(json.dumps(out, separators=(',', ':')) + '\n', encoding='utf8')
    print('wrote Factor312.json', flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
