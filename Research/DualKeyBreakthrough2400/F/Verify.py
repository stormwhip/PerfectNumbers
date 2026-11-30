"""Acceptance verifier for the (19,46) F packet (Certificate.json).

Run from the repository root or this directory:

    python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/F/Verify.py

Re-derives, with the reviewed in-repo kernels only (no external data):
  * q = sigma(19^46) and the ECPP-book primality of q, A6, A10, D;
  * the forced primes 43,71 | sigma(q^6), 23 | sigma(q^10) by complete trial
    division <= 10^6, and the roughness of sigma(q^12);
  * the complete direct domains v_A6 in 2..38, v_D in 41 values, v_A10 in 2..36;
  * the 13 published second-child exclusions (strict weighted price V > B);
  * the 81 joint q^6 price exclusions and the 157-cell forest status
    (101 closed / 56 open) with the exact integer lower-bound digit counts;
  * the joint (v_A10, v_23) domain: direct conditions (fixed-prime valuation
    consistency and X*A <= B) and every weighted-price exclusion/residual;
  * the q^12 564 -> 222 (81 outside / 141 inside) necessary level set.
"""
import sys, json, gzip, hashlib, time
from pathlib import Path
from math import gcd, prod
from itertools import count, product

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO / 'Research/FinalNight2400/TenNext'),
                str(REPO / 'Research/FinalNight2400/Ten'),
                str(REPO / 'Research/Night2400/B'),
                str(REPO / 'Research/Night2400'),
                str(REPO / 'Research/RootFiveNext'),
                str(REPO / 'Research/Conserved2400/C/Phase2')]
sys.set_int_max_str_digits(0)
from Price46 import price, sig, B
from InteriorPrice import Interior
from Balance import lower
import PrimeCheck as pc

Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
A10 = 4098026841288271
D = 1252106774386973
BOOK = REPO / 'Research/Night2400/C11/DeepLeaves.json.gz'
BOOK_SHA = 'ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b'
PASS = []


def ok(msg):
    PASS.append(msg)
    print('PASS', msg, flush=True)


def load_book():
    b = BOOK.read_bytes()
    assert hashlib.sha256(b).hexdigest() == BOOK_SHA, 'DeepLeaves packet changed'
    return json.loads(gzip.decompress(b))['ecpp']


def prove(n, book):
    if n < 2**64:
        assert pc.prime64(n), ('not prime', n)
        return 'prime64'
    assert str(n) in book, ('no ECPP chain', n)
    cur = n
    for row in book[str(n)]:
        assert row[0] == cur
        cur = pc.level(*row)
    assert pc.prime64(cur)
    return 'ecpp-book'


def dom(k, r):
    S = prod(sig(p, e) for p, e in [(19, 46), (Q, k)])
    X = 19**46 * Q**k
    C = S // gcd(S, X)
    c = 0
    s = C
    while s % r == 0:
        c += 1
        s //= r
    live, overflow = [], None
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
    out, rem = [], P
    for p in ps:
        if rem % p == 0:
            e = 0
            while rem % p == 0:
                rem //= p
                e += 1
            out.append([p, e])
    return out


def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def check_value6(cert):
    pairs = [(f, g) for f in range(2, 29, 2) for g in range(2, 35, 2)]
    excl = cert['value6']['excluded']
    assert len(pairs) == 238 and len(excl) == 81
    ex = {(f, g) for f, g in excl}
    for f, g in sorted(ex):
        V, Qv, E, XC = price([(19, 46), (Q, 6), (A6, f), (D, g)], [1, 2, 1, 1])
        assert V > B, ('value6 joint exclusion failed', f, g)
    ok('value6: 81 joint (v_A6,v_D) weighted-price exclusions V > 10^2400 re-derived')

    ch6 = cert['published_children']['A6_excluded']
    ch10 = cert['published_children']['A10_excluded']
    assert ch6 == list(range(30, 39, 2)) and ch10 == list(range(22, 37, 2))
    for f in ch6:
        V, *_ = price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
        assert V > B
    for f in ch10:
        V, *_ = price([(19, 46), (Q, 10), (A10, f)], [2, 4, 0 if f >= 28 else 2])
        assert V > B
    ok('value6/value10: 13 published second-child exclusions re-derived (strict price)')

    import Other46 as O
    assert (O.q, O.g0, O.D) == (Q, A6, D)
    cells = O.dom46()
    assert cells == [tuple(map(int, k.split(','))) for k in cert['value6']['cells']]
    stat = {}
    for f, g in cells:
        k, d = O.ordinary(f, g)
        stat['%d,%d' % (f, g)] = [k, d]
    assert stat == cert['value6']['cells'], 'forest status mismatch'
    closed = sum(1 for v in stat.values() if v[0] == 'closed')
    assert closed == 101 and len(stat) - closed == 56
    ok('value6: 157-cell frozen forest replayed: 101 closed, 56 open, exact bound digits agree')


def joint_state(f, h):
    rows = [(19, 46), (Q, 10), (A10, f), (23, h)]
    X = prod(p**e for p, e in rows)
    S = prod(sigma(p, e) for p, e in rows)
    for p, e in rows:
        t, n = S, 0
        while t % p == 0:
            t //= p
            n += 1
        if n > e:
            return 'inner', X
    A = S // gcd(S, X)
    if X * A > B:
        return 'size', X
    return 'live', X


def check_value10(cert):
    l10, o10 = dom(10, A10)
    l23, o23 = dom(10, 23)
    v = cert['value10']
    assert l10 == v['A10_domain_raw'] and o10 == v['A10_overflow']
    assert l23 == v['p23_domain'] and o23 == v['p23_overflow']
    assert len(l10) == 18 and len(l23) == 213 and o10 == 76 and o23 == 856
    ok('value10: direct domains re-derived (v_A10 in 2..36 raw, v_23 in 2..426)')
    cells = v['cells']
    assert len(cells) == 10 * 213
    for key, val in cells.items():
        f, h = map(int, key.split(','))
        st, _ = joint_state(f, h)
        if val[0] in ('inner', 'size'):
            assert st == val[0], ('direct status mismatch', key, st, val)
        else:
            assert st == 'live', ('should be live', key, st)
    inc = v['excluded']
    res = v['residual']
    assert len(inc) + len(res) + len(v['direct']) == len(cells)
    for key in inc:
        f, h = map(int, key.split(','))
        V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (23, h)], [1, 2, 1, 1])
        assert V > B, ('value10 exclusion failed', key)
        assert [len(E), len(str(V.numerator)) - len(str(V.denominator))] == inc[key][1:]
    for key in res:
        f, h = map(int, key.split(','))
        V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (23, h)], [1, 2, 1, 1])
        assert V <= B, ('residual cell is actually excluded', key)
        assert [len(E), len(str(V.numerator)) - len(str(V.denominator))] == res[key][1:]
    n = v['counts']
    assert n == {'excluded': len(inc), 'residual': len(res),
                 'direct': len(v['direct']), 'cells': len(cells)}
    ok('value10: joint domain = %d cells; %d direct-impossible, %d price-excluded, '
       '%d residual' % (n['cells'], n['direct'], n['excluded'], n['residual']))
    return n


def check_value12(cert):
    V, Qv, E, XC = price([(19, 46), (Q, 12)], [2, 4])
    assert V > B
    X, C, blocks = XC
    I = Interior({})
    price_fail = source_fail = remain = outside = no_out = 0
    pairs = []
    for vs in product(*(range(c + 1) for p, c, w in Qv)):
        a, j = vs
        m = prod(p**u for (p, c, w), u in zip(Qv, vs))
        lo = 2 * m - 1
        kk = prod(p**(w*u) for (p, c, w), u in zip(Qv, vs))
        top = B * kk // V
        if lo > top:
            price_fail += 1
            continue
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
    v = cert['value12']
    assert v['pairs'] == pairs
    assert (price_fail, source_fail) == (v['price_failers'], v['source_failers']) == (289, 53)
    assert (outside, no_out) == (v['outside_possible'], v['inside_required']) == (81, 141)
    ok('value12: 564 raw (a,j) -> 289 price / 53 source failers -> 222 necessary levels '
       '(81 outside-possible, 141 inside-required) re-derived')


def main(argv):
    t0 = time.time()
    raw = (HERE / 'Certificate.json').read_bytes()
    cert = json.loads(raw.decode('utf-8'))
    print('certificate sha256 =', hashlib.sha256(raw).hexdigest())
    assert cert['baseline'] == '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'
    assert cert['book_sha256'] == BOOK_SHA
    book = load_book()
    assert (19**47 - 1) // 18 == Q == sig(19, 46)
    prove(Q, book); prove(A6, book); prove(A10, book); prove(D, book)
    assert Q % 4 == 1 and A6 % 4 == 3 and A10 % 4 == 3 and D % 4 == 1
    assert sig(Q, 6) % A6 == 0 and sig(Q, 6) % D == 0 and sig(Q, 10) % A10 == 0
    ok('base: q=sigma(19^46), A6,A10,D certified prime; residues 1,3,3,1 mod 4; '
       'A6,D | sigma(q^6), A10 | sigma(q^10)')
    ps = primes_upto(10**6)
    F6 = small_factors((Q**7 - 1) // (Q - 1), ps)
    F10 = small_factors((Q**11 - 1) // (Q - 1), ps)
    F12 = small_factors((Q**13 - 1) // (Q - 1), ps)
    assert F6 == cert['forced']['sigma_q6'] == [[43, 1], [71, 1]]
    assert F10 == cert['forced']['sigma_q10'] == [[23, 1]]
    assert F12 == cert['forced']['sigma_q12'] == []
    ok('forced primes: 43,71 | sigma(q^6); 23 | sigma(q^10); no prime <= 10^6 divides '
       'sigma(q^12) (complete trial division)')

    l6, o6 = dom(6, A6)
    lD, oD = dom(6, D)
    assert l6 == list(range(2, 39, 2)) and o6 == 78
    assert len(lD) == 41 and oD == 110
    ok('value6: direct domains v_A6 in 2..38 (overflow 78), v_D in 41 values (overflow 110)')

    check_value6(cert)
    n10 = check_value10(cert)
    check_value12(cert)
    print('total seconds', round(time.time() - t0))
    print('PASS VERDICT: the three first values 6,10,12 of (19,46) remain open; exact '
          'residual domains registered; no canonical key or shard is closed by this packet.')
    print('EXIT 0')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
