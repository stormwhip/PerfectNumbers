"""Deeper recon for (19,276): anonymous block C, sigma(t^f) blocks, bank reach.

C = sigma(19^276)/(1109*1176672733) (352-353 digit cofactor; common to all four
residual first fibers).  For f in {2,8,16,28}, Phi_{f+1}(t) is the odd sigma
block of t^f (f+1 = 3,9,17,29); only some factors are stored in the bank.
This script records exact factorization status and bank coverage.
WSL only.  Writes recon2.json (discovery notes only; no acceptance claim).
"""
from math import gcd, isqrt
from pathlib import Path
import json
import sys

sys.set_int_max_str_digits(0)
R = Path('/mnt/e/PerfectNumbers')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/bank'))
import bank_query as BQ                                    # noqa: E402

T = 1176672733
Q = 90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529
BANK = BQ.Bank()
SMALL = [p for p in range(2, 200000) if all(p % q for q in range(2, isqrt(p) + 1))]


def is_prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def mr(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def rho(n, tries=8, rounds=2000000):
    if n % 2 == 0:
        return 2
    for c0 in range(1, tries + 1):
        x = y = 2
        d = 1
        c = c0
        nround = 0
        while d == 1 and nround < rounds:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
            nround += 1
        if 1 < d < n:
            return d
    return None


def factor_partial(n, maxbits=260, depth=0):
    out = {}
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out[p] = e
    comp = {}
    stack = [(n, depth)]
    while stack:
        m, dep = stack.pop()
        if m == 1:
            continue
        if is_prime64(m) or m.bit_length() <= 64 and mr(m):
            out[m] = out.get(m, 0) + 1
            continue
        if m.bit_length() > maxbits or dep > 8:
            comp[m] = comp.get(m, 0) + 1
            continue
        d = rho(m)
        if d is None:
            comp[m] = comp.get(m, 0) + 1
            continue
        stack.append((d, dep + 1))
        stack.append((m // d, dep + 1))
    return out, comp


def main():
    S19 = (19 ** 277 - 1) // 18
    C = S19 // (1109 * T)
    assert S19 == 1109 * T * C
    out = dict(T=T, S19_digits=len(str(S19)), C_digits=len(str(C)),
               C_probable_prime=mr(C), C_bits=C.bit_length(),
               C_head=str(C)[:60], Q_digits=len(str(Q)),
               Q_mr=mr(Q))
    # factorization status of the sigma blocks
    blocks = {}
    for f, idx in ((2, 3), (8, 9), (16, 17), (28, 29)):
        phi = (T ** idx - 1) // (T - 1)
        known, comp = factor_partial(phi)
        prod = 1
        for p, e in known.items():
            prod *= p ** e
        # bank contribution for this index (prime indices only)
        bk = BANK.lookup(f'{T} {idx}')
        bk = [q for q in bk if q > 2]
        entry = dict(idx=idx, phi_digits=len(str(phi)),
                     trial_known=[str(p) for p in sorted(known)],
                     trial_exponents={str(p): e for p, e in sorted(known.items())},
                     unknown=[str(c) for c in sorted(comp)],
                     unknown_digits=sum(len(str(c)) for c in sorted(comp)),
                     remaining_digits=len(str(phi // prod)) if phi != prod else 0,
                     bank_factors=[str(q) for q in bk],
                     bank_complete=(phi == __import__('math').prod(bk)))
        if idx == 17:
            entry['Q_divides'] = phi % Q == 0
            if entry['Q_divides']:
                entry['phi_over_Q_digits'] = len(str(phi // Q))
        blocks[f] = entry
        print(f'f={f} Phi_{idx}(t): {entry["phi_digits"]}d; known '
              f'{len(known)} primes; unknown {len(entry["unknown"])} parts '
              f'tot {entry["unknown_digits"]}d; bank {len(bk)} '
              f'{"COMPLETE" if entry["bank_complete"] else "partial"}', flush=True)
    out['blocks'] = blocks
    # bank reachability of the remaining large labels
    reach = {}
    for label, value in (('1109', 1109), ('C', C), ('Q', Q)):
        hits = {}
        for d in (2, 3, 5, 7, 11, 13, 17, 29):
            fs = BANK.lookup(f'{value} {d}')
            if fs:
                hits[d] = [str(x) for x in fs]
        reach[label] = dict(bits=value.bit_length(), keys=hits)
    out['bank_reach'] = reach
    (HERE / 'recon2.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('WROTE recon2.json')


if __name__ == '__main__':
    main()
