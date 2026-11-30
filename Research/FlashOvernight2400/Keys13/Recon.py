"""Root-13 exact-key recon: rebuild first-pivot domains, closed sets, gaps.

Reads only frozen baseline modules (Coverage/PivotCheck/Compose) and frozen
receipts.  Writes Residual13.json in this directory.  Discovery only.
"""
import json
import sys
from math import gcd, isqrt
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
R = ROOT / 'Research'
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Session20261126')]
from Coverage import FACTORS, PIVOTS, ORDER, B, domain, prime, prime64  # noqa: E402
from PivotCheck import C, exact_leaf, floor10  # noqa: E402

COV = R / 'AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json'
SECOND = {'13:6': [124, 150]}


def sieve(limit):
    bs = bytearray([1]) * (limit + 1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, isqrt(limit) + 1):
        if bs[i]:
            bs[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return [i for i in range(2, limit + 1) if bs[i]]


def trial(n, primes):
    fac = {}
    for p in primes:
        if n % p == 0:
            d = 0
            while n % p == 0:
                n //= p
                d += 1
            fac[p] = d
            if n == 1:
                break
    return fac, n


def main():
    cov = json.loads(COV.read_bytes())
    primes = sieve(10**6)
    out = {'B': B, 'keys': {}}
    for (p, e), fs in FACTORS.items():
        key = f'{p}:{e}'
        q = PIVOTS[p, e]
        live, tail, _ = domain(p, e)
        accepted = list(cov[key]['accepted'])
        for f2 in SECOND.get(key, ()):
            assert f2 in live and f2 not in accepted
            accepted.append(f2)
        accepted = sorted(set(accepted))
        openf = sorted(set(live) - set(accepted))
        rows = {}
        for f in openf:
            s = C.State([(p, e), (q, f)])
            assert not s.conflict
            base, X, D = s.base, s.X, s.D
            fac, rest = trial(D, primes)
            rows[f] = {
                'base_bits': base.bit_length(),
                'X_bits': X.bit_length(),
                'D_bits': D.bit_length(),
                'gap_plain_bits': max(0, B.bit_length() - base.bit_length()),
                'known': sorted(fac.items()),
                'known_product_bits': (1 if not fac else
                                       __import__('math').prod(
                                           z**d for z, d in fac.items()).bit_length()),
                'rest_bits': rest.bit_length(),
                'rest_is_prime64': bool(rest > 1 and rest < 2**64 and prime64(rest)),
                'D': str(D) if D.bit_length() <= 4096 else None,
            }
        out['keys'][key] = {
            'p': p, 'e': e, 'pivot': q,
            'domain_size': len(live), 'domain': live, 'raw_tail': tail,
            'accepted': accepted, 'open': openf,
            'n_accepted': len(accepted), 'n_open': len(openf),
            'rows': rows,
        }
        gaps = sorted(r['gap_plain_bits'] for r in rows.values())
        print(key, 'pivot', q, 'domain', len(live), 'accepted', len(accepted),
              'open', len(openf), 'gap bits min/med/max',
              (gaps[0], gaps[len(gaps) // 2], gaps[-1]) if gaps else None,
              'open f', openf[:12], '...', openf[-6:], flush=True)
    (H / 'Residual13.json').write_text(json.dumps(out), encoding='utf8')
    print('wrote Residual13.json', flush=True)


if __name__ == '__main__':
    main()
