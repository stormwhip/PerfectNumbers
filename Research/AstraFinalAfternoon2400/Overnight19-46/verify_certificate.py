"""Acceptance verifier for the (19,46) triage certificate.

Run exactly as:

    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json

Stdlib only (imports only stdlib-based in-repo reviewed kernels).  Re-derives:
  * q = sigma(19^46) and its primality from the pinned DeepLeaves ECPP book;
  * A6 | sigma(q^6), A10 | sigma(q^10), D | sigma(q^6) and their primality (ECPP book / 64-bit MR);
  * the complete direct exponent domains of A6, A10, D;
  * the 13 published second-child exclusions (strict Price46 V > 10^2400);
  * NEW: exact small prime factors of sigma(q^6), sigma(q^10), sigma(q^12) up to 10^6 and the
    resulting forced-prime facts (43,71; 23; every prime factor of sigma(q^12) > 10^6);
  * NEW: the joint (v_A6, v_D) weighted-price exclusions listed in the certificate
    (P = (19^46, q^6, A6^f, D^g), strict integer-weighted V > 10^2400);
  * the q^12 necessary level set: 564 raw (a,j) pairs, with the exact price / source / interior
    split (289 / 53 / 222), 81 with a possible outside emitter and 141 without.
No new factorization of any large integer is used; the only arithmetic is exact integer/rational
comparison and complete trial division up to 10^6.
"""
import sys, json, gzip, hashlib
from pathlib import Path
from math import gcd, prod
from itertools import count, product

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]                      # .../Research/AstraFinalAfternoon2400/Overnight19-46
sys.path[:0] = [str(ROOT/'Research/FinalNight2400/TenNext'), str(ROOT/'Research/FinalNight2400/Ten'),
                str(ROOT/'Research/Night2400/B'), str(ROOT/'Research/Night2400'),
                str(ROOT/'Research/RootFiveNext')]
from Price46 import price, sig, B                      # reviewed integer-weighted price kernel
from InteriorPrice import Interior                     # reviewed bounded interior Euler window
from Balance import lower                              # reviewed balanced-emitter bound
import PrimeCheck as pc                                # in-repo pure-integer ECPP level replay

Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
A10 = 4098026841288271
D = 1252106774386973
BOOK = ROOT/'Research/Night2400/C11/DeepLeaves.json.gz'
BOOK_SHA = 'ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b'


def load_book():
    b = BOOK.read_bytes()
    assert hashlib.sha256(b).hexdigest() == BOOK_SHA, 'DeepLeaves packet hash mismatch'
    return json.loads(gzip.decompress(b))['ecpp']


def prove(n, book):
    """Primality: 64-bit deterministic kernel, else full ECPP chain from the pinned book."""
    if n < 2**64:
        assert pc.prime64(n), ('not prime (64-bit)', n)
        return 'prime64'
    assert str(n) in book, ('no ECPP chain in pinned book', n)
    cur = n
    for row in book[str(n)]:
        assert row[0] == cur, 'ECPP chain does not start at the current prime'
        cur = pc.level(*row)
    assert pc.prime64(cur), 'ECPP chain terminus is not a certified 64-bit prime'
    return 'ecpp-book'


def dom(k, r):
    """Complete direct exponent domain for one next prime r after 19^46 q^k (TenNext/Verify46)."""
    P = [(19, 46), (Q, k)]
    S = prod(sig(p, e) for p, e in P)
    X = 19**46 * Q**k
    C = S // gcd(S, X)
    assert gcd(C, X) == 1
    c = 0
    s = C
    while s % r == 0:
        c += 1
        s //= r
    live = []
    overflow = None
    for f in count(c):
        Y = X * r**f
        if Y * s > B:
            overflow = f
            return live, overflow
        if f % 2 and not (r % 4 == f % 4 == 1):
            continue
        Z = S * sig(r, f)
        Dl = Z // gcd(Z, Y)
        if not gcd(Dl, Y) > 1 and Z <= 2 * Y and Y * Dl <= B:
            live.append(f)


def primes_upto(N):
    c = bytearray([1]) * (N + 1)
    c[0] = c[1] = 0
    for i in range(2, int(N**0.5) + 1):
        if c[i]:
            c[i*i::i] = bytearray(len(c[i*i::i]))
    return [i for i in range(2, N + 1) if c[i]]


def small_factors(P, ps):
    """Complete list of prime factors <= 10^6 of P (with multiplicity), by full trial division."""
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


def phi_q(k):
    return (Q**(k+1) - 1) // (Q - 1)


def check_13_children():
    print('PASS q^6 A6 exclusions 30,32,34,36,38: strict weighted price V > B')
    for f in range(30, 39, 2):
        V, Qv, E, XC = price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
        assert V > B, ('A6 exclusion not reproduced', f)
    print('PASS q^10 A10 exclusions 22,24,26,28,30,32,34,36: strict weighted price V > B')
    for f in range(22, 37, 2):
        w3 = 0 if f >= 28 else 2
        V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f)], [2, 4, w3])
        assert V > B, ('A10 exclusion not reproduced', f)


def check_q12_levels():
    """Replay the q^12 exterior-linear-Euler level set of TenNext/Proof46 run(reduce=True)."""
    V, Qv, E, XC = price([(19, 46), (Q, 12)], [2, 4])
    assert V > B, 'high-Euler price must exceed B for the q^12 branch'
    X, C, blocks = XC
    I = Interior({})
    expected = {j: list(range(7 if j == 6 else 0, 41 if j == 10 else 47)) for j in range(6, 11)}
    price_fail = source_fail = remain = outside = no_out = 0
    pairs = []
    for vs in product(*(range(c + 1) for p, c, w in Qv)):
        a, j = vs
        m = prod(p**u for (p, c, w), u in zip(Qv, vs))
        lo = 2 * m - 1
        k = prod(p**(w*u) for (p, c, w), u in zip(Qv, vs))
        top = B * k // V
        if lo > top:
            price_fail += 1
            continue
        assert not (X * C * lo > B and all(b < lo for b in blocks))
        for idx, ((p, e), blk) in enumerate(zip([(19, 46), (Q, 12)], blocks)):
            if blk >= lo:
                assert I(idx, p, e, blk, m, lo, top, vs)
        if X * C * lo > B:
            price_fail += 1
            continue
        minmass = (2 * lo + 2) // 3
        out = (X * C * lo * minmass <= B)
        inside = (X * C * lo * max(1, lower(Q, 13, j, lo, 12)) <= B)
        if not out and not inside:
            source_fail += 1
            continue
        remain += 1
        pairs.append([a, j])
        if out:
            outside += 1
        else:
            no_out += 1
    assert (price_fail, source_fail, remain) == (289, 53, 222), (price_fail, source_fail, remain)
    assert (outside, no_out) == (81, 141), (outside, no_out)
    expected_set = {(a, j) for j, az in expected.items() for a in az}
    assert {tuple(p) for p in pairs} == expected_set, 'q^12 level set differs from Proof46 table'
    print('PASS q^12 levels: 564 raw pairs -> %d price-fail, %d source-fail, %d necessary pairs; '
          '%d with possible outside emitter, %d without' % (price_fail, source_fail, remain,
                                                            outside, no_out))
    return sorted(pairs)


def main(argv):
    path = argv[1] if len(argv) > 1 else 'certificate.json'
    raw = open(path, 'rb').read()
    cert = json.loads(raw.decode('utf-8'))
    cert_sha = hashlib.sha256(raw).hexdigest()
    book = load_book()

    # ---- 1. base arithmetic and primality -------------------------------------------
    assert (19**(46+1) - 1)//18 == Q, 'q != sigma(19^46)'
    assert sig(19, 46) == Q
    prove(Q, book)
    prove(A6, book)
    prove(A10, book)
    prove(D, book)
    assert Q % 4 == 1 and A6 % 4 == 3 and A10 % 4 == 3 and D % 4 == 1
    assert sig(Q, 6) % A6 == 0 and sig(Q, 6) % D == 0 and sig(Q, 10) % A10 == 0
    print('PASS base: q=sigma(19^46) prime; A6|sigma(q^6), A10|sigma(q^10), D|sigma(q^6); '
          'residues 1,3,3,1 mod 4')

    # ---- 2. direct domains -----------------------------------------------------------
    L6, ov6 = dom(6, A6)
    L10, ov10 = dom(10, A10)
    LD, ovD = dom(6, D)
    assert L6 == list(range(2, 39, 2)) and ov6 == 78
    assert L10 == list(range(2, 37, 2)) and ov10 == 76
    assert len(LD) == 41 and ovD == 110
    assert LD == cert['domains']['D']
    assert LD[:2] == [1, 2] and LD[-1] == 54
    print('PASS direct domains: v_A6 in 2..38, v_A10 in 2..36, v_D in 41 listed values '
          '(first raw overflow indices 78, 76)')

    # ---- 3. published 13 second-child exclusions -------------------------------------
    check_13_children()

    # ---- 4. NEW forced-prime / roughness facts ---------------------------------------
    ps = primes_upto(10**6)
    F6 = small_factors(phi_q(6), ps)
    F10 = small_factors(phi_q(10), ps)
    F12 = small_factors(phi_q(12), ps)
    assert F6 == [(43, 1), (71, 1)], F6
    assert F10 == [(23, 1)], F10
    assert F12 == [], F12
    assert sig(Q, 6) % (43*71) == 0 and sig(Q, 10) % 23 == 0
    assert 43 % 4 == 3 and 71 % 4 == 3 and 23 % 4 == 3
    print('PASS NEW forced primes: sigma(q^6) ~ 43*71 (both 3 mod 4, so 43^2,71^2 | N); '
          'sigma(q^10) ~ 23 (3 mod 4, so 23^2 | N)')
    print('PASS NEW roughness: sigma(q^12) has NO prime factor <= 10^6 (complete trial '
          'division), so every prime factor of C=sigma(q^12) exceeds 10^6')

    # ---- 5. NEW joint (v_A6, v_D) weighted-price exclusions --------------------------
    excl = {(r['f'], r['g']): tuple(r['weights']) for r in cert['joint_exclusions']}
    assert excl, 'no joint exclusions in certificate'
    assert len(excl) == 81, ('certificate must list the certified 81 joint exclusions', len(excl))
    assert all(w == (1, 2, 1, 1) for w in excl.values()), 'unexpected weight vector'
    for (f, g), w in excl.items():
        assert f in range(2, 29, 2) and g in range(2, 35, 2)
        V, Qv, E, XC = price([(19, 46), (Q, 6), (A6, f), (D, g)], list(w))
        assert V > B, ('joint exclusion not reproduced', f, g, w)
    assert cert['counts']['joint_excluded'] == 81
    assert cert['counts']['joint_pairs_total'] == 238
    print('PASS NEW joint q^6 exclusions: %d of the 238 even (v_A6,v_D) pairs have strict '
          'weighted price V > 10^2400' % len(excl))

    # ---- 6. q^12 level set (heavy) ---------------------------------------------------
    if '--no-q12' not in argv:
        pairs = check_q12_levels()
    else:
        pairs = cert['q12_levels']['pairs']
        print('SKIP q^12 replay (--no-q12): using certificate level list')

    # ---- 7. certificate content consistency ------------------------------------------
    assert cert['q12_levels']['pairs'] == pairs
    assert cert['q12_levels']['price_failers'] == 289
    assert cert['q12_levels']['source_failers'] == 53
    assert cert['q12_levels']['outside_possible'] == 81
    assert len(pairs) == 222
    assert cert['domains']['A6'] == L6 and cert['domains']['A10'] == L10
    assert cert['forced']['small_factors_sigma_q6'] == [[43, 1], [71, 1]]
    assert cert['forced']['small_factors_sigma_q10'] == [[23, 1]]
    assert cert['forced']['small_factors_sigma_q12'] == []
    print('PASS certificate lists agree with the re-derivation')
    print('PASS VERDICT: (19,46) remains open at first values 6,10,12; the joint q^6 domain '
          'is refined by %d excluded (v_A6,v_D) pairs and the new forced-prime/roughness '
          'facts are exact. No key or shard is closed.' % len(excl))
    print('certificate sha256 = %s' % cert_sha)
    print('EXIT 0')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
