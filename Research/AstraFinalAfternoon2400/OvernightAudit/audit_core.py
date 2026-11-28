"""Audit core: independent recomputation of the (19,46) triage claims (except the 81 pairs,
which are audited separately by audit_joint.py using audit_price.weighted_price).

Checks:
  (1) q = sigma(19^46) primality via the pinned DeepLeaves ECPP book; q = 1 mod 4;
  (2) A6/A10/D reconstruction, divisibility, exact direct domains (v_A6 2..38, v_A10 2..36,
      v_D 41 values) and overflow indices (78, 76, 110); published exclusions reproduced with
      our own weighted price;
  (3) exact small prime factors of Phi_7(q), Phi_11(q), Phi_13(q) up to 10^6 (complete trial
      division), 43,71,23 = 3 mod 4;
  (5) q^12 level set 564 -> 289 price / 53 source / 222 necessary, 81 outside / 141 inside,
      with our own weighted price and our own balance-lower formula; count of vectors requiring
      the reviewed interior-Euler window check; inside-slack statistics for the obstruction map.
Writes audit_core.json with all recomputed data (certificate comparison happens in the report).
"""
import sys, json, gzip, hashlib, time
from pathlib import Path
from math import gcd, prod, isqrt
sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # .../Research/AstraFinalAfternoon2400
REPO = HERE.parents[2]                      # .../PerfectNumbers
sys.path[:0] = [str(REPO/'Research/RootFiveNext'), str(HERE)]
import PrimeCheck as pc
from audit_price import weighted_price, B, sigma, vp

Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
A10 = 4098026841288271
D = 1252106774386973
BOOK = REPO/'Research/Night2400/C11/DeepLeaves.json.gz'
BOOK_SHA = 'ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b'
MR = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def prime64(n):
    if not (2 <= n < 2**64):
        return False
    for p in MR:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in MR:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def prove(n, book):
    if n < 2**64:
        assert prime64(n)
        return 'prime64'
    assert str(n) in book, 'no pinned ECPP chain'
    cur = n
    for row in book[str(n)]:
        assert row[0] == cur
        cur = pc.level(*row)               # repo-wide reviewed pure-integer ECPP level kernel
    assert prime64(cur)
    return 'ecpp-book'


def primes_upto(N):
    c = bytearray([1]) * (N + 1)
    c[0] = c[1] = 0
    for i in range(2, isqrt(N) + 1):
        if c[i]:
            c[i*i::i] = bytearray(len(c[i*i::i]))
    return [i for i in range(2, N + 1) if c[i]]


def small_factors(P, ps):
    out = []
    rem = P
    for p in ps:
        if rem % p == 0:
            e = 0
            while rem % p == 0:
                rem //= p
                e += 1
            out.append((p, e))
    return out


def phi(k):
    return (Q**(k + 1) - 1) // (Q - 1)


def direct_domain(k, r):
    """Same necessary-condition filter as the published direct domains (own implementation)."""
    P = [(19, 46), (Q, k)]
    S = prod(sigma(p, e) for p, e in P)
    X = 19**46 * Q**k
    C = S // gcd(S, X)
    assert gcd(C, X) == 1
    c = 0
    s = C
    while s % r == 0:
        c += 1
        s //= r
    live, overflow = [], None
    f = c
    while True:
        Y = X * r**f
        if Y * s > B:
            overflow = f
            break
        if f % 2 == 1 and not (r % 4 == f % 4 == 1):
            f += 1
            continue
        Z = S * sigma(r, f)
        Dl = Z // gcd(Z, Y)
        if not gcd(Dl, Y) > 1 and Z <= 2 * Y and Y * Dl <= B:
            live.append(f)
        f += 1
    return live, overflow


def balance_lower(center, odd_index, s, qmin, d):
    """Own transcription of the reviewed balanced-emitter formula (Balance.lower)."""
    from fractions import Fraction
    assert 0 <= s <= d and d <= odd_index - 1 and qmin >= 3 and odd_index % 2 == 1
    W = center**odd_index
    Y = center**s
    Delta = W // Y
    return Fraction(Y * qmin, max(W, qmin) * (Delta + 4))


def main():
    out = {}
    t0 = time.time()
    # --- (1) q ---
    b = BOOK.read_bytes()
    assert hashlib.sha256(b).hexdigest() == BOOK_SHA, 'DeepLeaves SHA mismatch'
    book = json.loads(gzip.decompress(b))['ecpp']
    assert (19**47 - 1) // 18 == Q and sigma(19, 46) == Q
    out['q'] = {'value': str(Q), 'prime': prove(Q, book), 'mod4': Q % 4,
                'book_rows': len(book[str(Q)])}
    assert Q % 4 == 1
    print('PASS (1) q = sigma(19^46) prime via pinned ECPP chain; q = 1 mod 4', flush=True)

    # --- (2) A6/A10/D ---
    out['A6'] = {'value': str(A6), 'prime': prove(A6, book), 'mod4': A6 % 4,
                 'divides_sigma_q6': sigma(Q, 6) % A6 == 0}
    out['A10'] = {'value': str(A10), 'prime': prove(A10, book), 'mod4': A10 % 4,
                  'divides_sigma_q10': sigma(Q, 10) % A10 == 0}
    out['D'] = {'value': str(D), 'prime': prove(D, book), 'mod4': D % 4,
                'divides_sigma_q6': sigma(Q, 6) % D == 0}
    assert all([out['A6']['divides_sigma_q6'], out['A10']['divides_sigma_q10'],
                out['D']['divides_sigma_q6']])
    L6, ov6 = direct_domain(6, A6)
    L10, ov10 = direct_domain(10, A10)
    LD, ovD = direct_domain(6, D)
    out['domains'] = {'A6': L6, 'A10': L10, 'D': LD,
                      'overflow': {'A6': ov6, 'A10': ov10, 'D': ovD}}
    assert L6 == list(range(2, 39, 2)), L6
    assert L10 == list(range(2, 37, 2)), L10
    assert len(LD) == 41 and ovD == 110
    assert ov6 == 78 and ov10 == 76
    print('PASS (2) direct domains: v_A6 2..38 (overflow 78), v_A10 2..36 (overflow 76), '
          'v_D 41 values (overflow 110)', flush=True)

    # published second-child exclusions, recomputed with OUR price implementation
    ex6 = []
    for f in range(30, 39, 2):
        V, Qv, caps, E = weighted_price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
        ex6.append((f, bool(V > B)))
        assert V > B, ('A6 child not excluded', f)
    ex10 = []
    for f in range(22, 37, 2):
        V, Qv, caps, E = weighted_price([(19, 46), (Q, 10), (A10, f)],
                                        [2, 4, 0 if f >= 28 else 2])
        ex10.append((f, bool(V > B)))
        assert V > B, ('A10 child not excluded', f)
    out['published_exclusions_recomputed'] = {'A6': ex6, 'A10': ex10,
                                              'A6_left': [f for f in L6 if f not in range(30, 39, 2)],
                                              'A10_left': [f for f in L10 if f not in range(22, 37, 2)]}
    assert out['published_exclusions_recomputed']['A6_left'] == list(range(2, 29, 2))
    assert out['published_exclusions_recomputed']['A10_left'] == list(range(2, 21, 2))
    print('PASS (2) 13 published second-child exclusions reproduced (own price); remaining '
          'v_A6 even 2..28, v_A10 even 2..20', flush=True)

    # --- (3) forced primes / roughness ---
    ps = primes_upto(10**6)
    F6 = small_factors(phi(6), ps)
    F10 = small_factors(phi(10), ps)
    F12 = small_factors(phi(12), ps)
    out['forced'] = {'sigma_q6': F6, 'sigma_q10': F10, 'sigma_q12': F12, 'bound': 10**6}
    assert F6 == [(43, 1), (71, 1)], F6
    assert F10 == [(23, 1)], F10
    assert F12 == [], F12
    assert (43 * 71) and sigma(Q, 6) % (43 * 71) == 0 and sigma(Q, 10) % 23 == 0
    assert 43 % 4 == 3 and 71 % 4 == 3 and 23 % 4 == 3
    print('PASS (3) exact trial division <= 1e6: sigma(q^6) small primes 43,71; sigma(q^10) 23; '
          'sigma(q^12) none', flush=True)

    # --- (5) q^12 level set ---
    V, Qv, caps, E = weighted_price([(19, 46), (Q, 12)], [2, 4])
    X = 19**46 * Q**12
    S = Q * sigma(Q, 12)
    C = S // gcd(S, X)
    blocks = [Q // gcd(Q, X), sigma(Q, 12) // gcd(sigma(Q, 12), X)]
    assert prod(blocks) == C
    out['q12_price'] = {'V_gt_B': bool(V > B), 'V_bits': V.numerator.bit_length(),
                        'E_count': len(E), 'caps': list(caps)}
    price_fail = source_fail = remain = outside = no_out = interior_needed = 0
    pairs, noout_slack = [], []
    for a in range(caps[0] + 1):
        for j in range(caps[1] + 1):
            m = 19**a * Q**j
            lo = 2 * m - 1
            k = 19**(2 * a) * Q**(4 * j)
            top = B * k // V
            if lo > top:
                price_fail += 1
                continue
            needs_interior = False
            for (p, e), blk in zip([(19, 46), (Q, 12)], blocks):
                if blk >= lo:
                    needs_interior = True
            if needs_interior:
                interior_needed += 1
            if X * C * lo > B:
                price_fail += 1
                continue
            minmass = (2 * lo + 2) // 3
            o = (X * C * lo * minmass <= B)
            low = balance_lower(Q, 13, j, lo, 12)
            ins = (X * C * lo * max(1, low) <= B)
            if not o and not ins:
                source_fail += 1
                continue
            remain += 1
            pairs.append([a, j])
            if o:
                outside += 1
            else:
                no_out += 1
                if low > 1:
                    ratio = B / (X * C * lo * low)
                    noout_slack.append((a, j, ratio))
    out['q12_levels'] = {'price_fail': price_fail, 'source_fail': source_fail,
                         'necessary': remain, 'outside': outside, 'no_out': no_out,
                         'interior_check_vectors': interior_needed,
                         'pairs': sorted(pairs)}
    assert (price_fail, source_fail, remain) == (289, 53, 222), (price_fail, source_fail, remain)
    assert (outside, no_out) == (81, 141), (outside, no_out)
    # obstruction-map slack statistics
    thr = 10**6
    small = [(a, j) for a, j, r in noout_slack if r < thr]
    ratios = [r for _, _, r in noout_slack]
    import math
    def log10(fr):
        return (fr.numerator.bit_length() - fr.denominator.bit_length()) * math.log10(2)
    out['q12_slack'] = {'n': len(ratios), 'min_log10': log10(min(ratios)),
                        'max_log10': log10(max(ratios)),
                        'below_1e6': small}
    print('PASS (5) q^12: 564 -> %d price / %d source / %d necessary; %d outside / %d inside; '
          'interior-window vectors %d' % (price_fail, source_fail, remain, outside, no_out,
                                          interior_needed), flush=True)
    print('   inside slack range 10^%.2f..10^%.2f; levels with slack < 1e6: %s'
          % (out['q12_slack']['min_log10'], out['q12_slack']['max_log10'], small), flush=True)
    out['times'] = {'seconds': round(time.time() - t0, 1)}
    json.dump(out, open(HERE/'audit_core.json', 'w'), indent=0)
    print('wrote audit_core.json in', out['times']['seconds'], 's', flush=True)


if __name__ == '__main__':
    main()
