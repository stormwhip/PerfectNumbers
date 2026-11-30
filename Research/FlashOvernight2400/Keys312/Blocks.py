"""Re-verify the anonymous-block facts for the open single-key shards (31,456),(31,466).

For a prime length l = 457 / 467 and base p=31 the block is Phi_l(31) = (31^l-1)/30.
Every prime factor q of Phi_l(31) with q not dividing l satisfies ord_q(31) = l, hence
q = 1 mod l, and since q is odd q = 1 mod 2l.  We prove: non-square, composite with an
explicit Fermat witness, and no prime factor <= 10^8 by exhaustive trial division of the
arithmetic progression 1 mod 2l in that range.

Exit 0 iff all statements hold.
"""
import sys
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 10 ** 8
RESULTS = HERE / 'certs' / 'Blocks456_466.json'


def phi(p, l):
    return (p ** l - 1) // (p - 1)


def ap_rough(l, limit):
    """All integers 1 mod 2l <= limit, sieved; returns list of survivors."""
    mod = 2 * l
    K = (limit - 1) // mod
    a = bytearray(b'\1') * (K + 1)
    a[0] = 0
    m = isqrt(limit) + 1
    sieve = bytearray(b'\1') * (m + 1)
    sieve[:2] = b'\0\0'
    for p in range(2, isqrt(m) + 1):
        if sieve[p]:
            sieve[p * p::p] = bytes((m - p * p) // p + 1)
    for p in [i for i in range(2, m + 1) if sieve[i]]:
        if mod % p == 0:
            continue
        k0 = ((-pow(mod % p, -1, p)) % p) or p
        if k0 <= K:
            a[k0::p] = bytes((K - k0) // p + 1)
    return [mod * k + 1 for k in range(1, K + 1) if a[k]]


def fermat_witness(n):
    for a in (2, 3, 5, 7, 11, 13):
        if pow(a, n - 1, n) != 1:
            return a
    return None


def main():
    import json
    out = {}
    ok = True
    for l in (457, 467):
        n = phi(31, l)
        d = len(str(n)) - 1
        nsq = isqrt(n) ** 2 != n
        wit = fermat_witness(n)
        comp = wit is not None
        cand = ap_rough(l, LIMIT)
        factors = [q for q in cand if n % q == 0]
        # every prime factor not dividing l is 1 mod 2l; test the exceptional index l
        exc = n % l == 0
        rec = {'key': '(31,%d)' % l, 'block': 'Phi_%d(31)' % l, 'digits': d,
               'non_square': nsq, 'composite_fermat_witness': wit, 'composite': comp,
               'ap_mod': 2 * l, 'ap_candidates_le_1e8': len(cand),
               'factors_found_le_1e8': factors, 'exceptional_l_divides': exc}
        out[str(l)] = rec
        print(json.dumps(rec), flush=True)
        ok = ok and nsq and comp and not factors
    (HERE / 'certs').mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(out, indent=1) + '\n', encoding='utf8')
    print('PASS' if ok else 'FAIL', flush=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    assert __debug__
    main()
