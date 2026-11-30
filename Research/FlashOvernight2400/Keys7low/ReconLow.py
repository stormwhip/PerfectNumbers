"""Recon for root-7 low keys (7,4),(7,6),(7,10),(7,16),(7,24): rebuild exact
first-pivot domains and direct second-level cell counts, measure base gaps.

Discovery only; acceptance is replayed later by the frozen Compose kernel.
Run: python -I -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/ReconLow.py
"""
import json
import sys
import time
import gzip
from math import gcd, prod
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Seven'))
sys.path.insert(0, str(R / 'Session20261126'))
from VerifyForest import exact_state, child_domain, C, B   # noqa: E402
import sympy   # noqa: E402

EKES = (4, 6, 10, 16, 24)
B_BITS = B.bit_length()


def sig(p, h):
    return (p ** (h + 1) - 1) // (p - 1)


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\x00\x00'
    i = 2
    while i * i <= n:
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
        i += 1
    return [i for i in range(3, n + 1, 2) if s[i]]


PS = primes_upto(10 ** 6)


def trial_fac(n):
    fac = {}
    u = n
    for q in PS:
        if q * q > u:
            break
        if u % q == 0:
            c = 0
            while u % q == 0:
                u //= q
                c += 1
            fac[q] = c
    return fac, u


def small_divisors(n):
    fac, rem = trial_fac(n)
    return fac, rem


def key_info(e):
    A = sig(7, e)
    assert A % 2 == 1
    fac = sympy.factorint(A)
    assert prod(q ** c for q, c in fac.items()) == A
    pivot = max(fac)
    domain, tail = child_domain([(7, e)], (19,), pivot)
    rows = []
    for ks in sorted(domain, key=int):
        f = int(ks)
        P = domain[ks]
        live, X, D, n = exact_state(P, (19,))
        assert live
        base = X * D
        gap = B_BITS - base.bit_length()
        sfac, srem = small_divisors(D)
        rows.append(dict(f=f, base_bits=base.bit_length(), d_bits=D.bit_length(),
                         gap_bits=gap, small=sfac, rem_bits=srem.bit_length()))
    return dict(e=e, A_bits=A.bit_length(), A_fac={int(q): int(c) for q, c in fac.items()},
                pivot=int(pivot), pivot_mod4=int(pivot % 4),
                domain=sorted(map(int, domain)), tail=int(tail), direct=len(domain), rows=rows)


def main():
    out = dict(keys={}, packs={})
    for e in EKES:
        t0 = time.time()
        info = key_info(e)
        out['keys'][str(e)] = info
        print('KEY (7,%2d) A=%s pivot=%d(%d mod4) direct=%d tail=%d  [%.1fs]'
              % (e, info['A_fac'], info['pivot'], info['pivot_mod4'], info['direct'],
                 info['tail'], time.time() - t0), flush=True)
        gaps = [r['gap_bits'] for r in info['rows']]
        for r in info['rows'][:6]:
            print('   f=%3d base_bits=%4d D_bits=%4d gap=%4d small=%s rem=%d'
                  % (r['f'], r['base_bits'], r['d_bits'], r['gap_bits'],
                     r['small'], r['rem_bits']), flush=True)
        if gaps:
            print('   gap min/median/max %d/%d/%d' % (min(gaps), sorted(gaps)[len(gaps)//2],
                                                      max(gaps)), flush=True)

    # (7,16) frozen pack replay bookkeeping (structure only, no unit evaluation yet)
    pth = R / 'FinalNight2400/LowSeven/Seven16.json.gz'
    raw = json.loads(gzip.decompress(pth.read_bytes()))
    assert set(raw) == {'p', 'e', 'pivot', 'ecpp', 'cases'}, set(raw)
    assert raw['p'] == 7 and raw['e'] == 16 and raw['pivot'] == 2767631689
    covered = sorted(map(int, raw['cases']))
    dom = out['keys']['16']['domain']
    assert set(covered) <= set(dom), (set(covered) - set(dom))
    gem = [85, 102, 108]
    assert set(gem) <= set(dom) - set(covered), (set(gem) - set(dom))
    out['packs']['7x16'] = dict(path=str(pth.relative_to(R)),
                                sha256=__import__('hashlib').sha256(pth.read_bytes()).hexdigest(),
                                covered=covered, gemini=gem,
                                remaining=sorted(set(dom) - set(covered) - set(gem)))
    print('7x16 pack: direct %d covered %d gemini %s remaining %d'
          % (len(dom), len(covered), gem, len(out['packs']['7x16']['remaining'])), flush=True)
    print('7x16 remaining list:', out['packs']['7x16']['remaining'], flush=True)

    (HERE / 'ReconLow.json').write_text(json.dumps(out, separators=(',', ':')))
    print('WROTE', HERE / 'ReconLow.json', flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
