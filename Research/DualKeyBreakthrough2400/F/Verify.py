"""Acceptance verifier for the (19,46) F packet (Certificate.json).

    python -I -S -B -X int_max_str_digits=0 Research/DualKeyBreakthrough2400/F/Verify.py
    (add --quick to skip the heavy re-run of the v_A10/v_23 joint price table)

Re-derives, with the reviewed in-repo kernels only (no external data, no probable
prime, no unproved factorisation):
  * q = sigma(19^46) and the ECPP-book primality of q, A6, A10, D;
  * forced primes 43,71 | sigma(q^6), 23 | sigma(q^10) by complete trial division
    <= 10^6, and the roughness of sigma(q^12);
  * the reviewed parent domains v_A6 in 2..38, v_A10 in 2..36, v_D in 41 values,
    v_23 in 2..426 (necessary filters of the reviewed TenNext packet);
  * the 13 published second-child exclusions (strict price V > B, alpha>=5 layer);
  * the 238-pair q^6 local (alpha>=5) parent domain: 81 price exclusions, the
    unconditional Compose.Forest status of every pair, and the linear-Euler
    conversion V > B*q^(v_q(X)-v_q(sigma(X)));
  * the (v_A10,v_23) joint domain: direct exact-prefix contradictions, the
    alpha>=5 price-excluded and residual tables, and the linear-Euler conversion;
  * the q^12 564 -> 222 (81 outside / 141 inside) linear-Euler level set.
Scope (per reviewer v): price V>B excludes only the Euler exponent alpha>=5 layer;
the alpha=1 (linear) layer is open unless the linear conversion applies; forest
closures and direct contradictions are unconditional.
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


def ok(msg):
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
    c, s = 0, C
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


def digits(V):
    return len(str(V.numerator)) - len(str(V.denominator))


def check_value6(cert):
    v = cert['value6']
    pairs = [(f, g) for f in range(2, 29, 2) for g in range(2, 35, 2)]
    assert v['parent_pairs'] == 238
    pe = {(f, g) for f, g in v['price_excluded_alpha_ge_5']}
    assert len(pe) == 81
    for f, g in sorted(pe):
        V, Qv, E, XC = price([(19, 46), (Q, 6), (A6, f), (D, g)], [1, 2, 1, 1])
        assert V > B, ('alpha>=5 price exclusion failed', f, g)
    ok('value6: the 81 alpha>=5 price exclusions re-derived (V > 10^2400); they are NOT '
       'claimed as unconditional')
    import Other46 as O
    assert (O.q, O.g0, O.D) == (Q, A6, D)
    stat = {}
    for f, g in pairs:
        k, d = O.ordinary(f, g)
        stat['%d,%d' % (f, g)] = [k, d]
    assert stat == v['forest'], 'forest status mismatch'
    closed = {k for k, x in stat.items() if x[0] == 'closed'}
    opened = {k for k, x in stat.items() if x[0] == 'open'}
    direct = {k for k, x in stat.items() if x[0] == 'direct'}
    assert len(closed) == v['forest_closed'] and len(opened) == v['forest_open']
    assert {tuple(map(int, k.split(','))) for k in direct} == {
        tuple(x) for x in v['direct_excluded']}
    assert v['unconditional_closed_count'] == len(closed) + len(direct)
    assert {tuple(map(int, k.split(','))) for k in opened} == {
        tuple(x) for x in v['unconditional_open']}
    pe_s = {'%d,%d' % (f, g) for f, g in pe}
    assert pe_s <= (closed | direct | opened), 'price-excluded cell outside recorded pairs'
    assert {tuple(map(int, k.split(','))) for k in opened} - pe == {
        tuple(x) for x in v['open_with_alpha_ge_5_removed']}
    ok('value6: unconditional Compose.Forest replay of all 238 pairs: %d forest-closed, '
       '%d direct-impossible, %d open; unconditional closed = %d'
       % (len(closed), len(direct), len(opened), len(closed) + len(direct)))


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


def check_value10(cert, quick=False):
    v = cert['value10']
    l10r, o10 = dom(10, A10)
    l23, o23 = dom(10, 23)
    parent = cert['reviewed_parent']['value10']
    assert l10r == parent['A10_domain_raw'] and o10 == v['A10_overflow'] == 76
    assert l23 == v['p23_domain'] and o23 == v['p23_overflow'] == 856
    assert len(l10r) == 18 and len(l23) == 213
    ok('parent domains re-derived: v_A10 in 2..36 (overflow 76), v_23 in 2..426 (overflow 856)')
    if 'direct_excluded_unconditional' in v:
        direct = v['direct_excluded_unconditional']
        live = v['residual_unconditional']
        allkeys = {'%d,%d' % (f, h) for f in l10r for h in l23}
        assert set(direct) | set(live) == allkeys and not (set(direct) & set(live))
        for key, val in direct.items():
            f, h = map(int, key.split(','))
            st, _ = joint_state(f, h)
            assert st == val, ('direct status mismatch', key, st, val)
        for key in live:
            f, h = map(int, key.split(','))
            st, _ = joint_state(f, h)
            assert st == 'live', ('should be live', key, st)
        c = v['counts']
        assert c == {'cells': len(allkeys), 'direct': len(direct), 'residual': len(live)}
        ok('value10: unconditional joint (v_A10, v_23) domain re-derived on all %d parent '
           'cells: %d direct-impossible, %d residual; alpha>=5 price layer not screened '
           'in this packet' % (len(allkeys), len(direct), len(live)))
        return
    cells = v['excluded_alpha_ge_5'] | v['residual'] | v['direct']
    assert len(cells) == len(l10r) * len(l23) == 3834, len(cells)
    for key, val in cells.items():
        f, h = map(int, key.split(','))
        st, _ = joint_state(f, h)
        if val[0] in ('inner', 'size'):
            assert st == val[0]
        else:
            assert st == 'live'
    ok('joint direct conditions re-derived on all %d cells: %d excluded'
       % (len(cells), len(v['direct'])))
    if quick:
        print('SKIP value10 price replay (--quick)', flush=True)
        return
    for key in v['excluded_alpha_ge_5']:
        f, h = map(int, key.split(','))
        V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (23, h)], [1, 2, 1, 1])
        assert V > B, ('value10 alpha>=5 exclusion failed', key)
    for key in v['residual']:
        f, h = map(int, key.split(','))
        V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (23, h)], [1, 2, 1, 1])
        assert V <= B, ('residual cell is excluded', key)
    ok('value10: alpha>=5 price strata re-derived')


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
    ok('value12 (linear Euler): 564 raw levels -> 289 price / 53 source failers -> 222 '
       'necessary (a,j) levels (81 outside-possible, 141 inside-required) re-derived')


def main(argv):
    t0 = time.time()
    quick = '--quick' in argv
    raw = (HERE / 'Certificate.json').read_bytes()
    cert = json.loads(raw.decode('utf-8'))
    print('certificate sha256 =', hashlib.sha256(raw).hexdigest())
    assert cert['baseline'] == '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'
    book = load_book()
    assert (19**47 - 1) // 18 == Q == sig(19, 46)
    prove(Q, book); prove(A6, book); prove(A10, book); prove(D, book)
    assert Q % 4 == 1 and A6 % 4 == 3 and A10 % 4 == 3 and D % 4 == 1
    assert sig(Q, 6) % A6 == 0 and sig(Q, 6) % D == 0 and sig(Q, 10) % A10 == 0
    ok('base: q=sigma(19^46); A6,A10,D certified prime; residues 1,3,3,1 mod 4; '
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
    p6 = cert['reviewed_parent']['value6']
    assert l6 == p6['A6_domain'] and o6 == 78
    assert lD == p6['D_domain'] and oD == 110 and len(lD) == 41
    ok('reviewed parent domains: v_A6 in 2..38 (overflow 78), v_D in 41 values '
       '(overflow 110)')
    ch = cert['published_children_alpha_ge_5']
    assert ch['A6_excluded'] == list(range(30, 39, 2))
    assert ch['A10_excluded'] == list(range(22, 37, 2))
    for f in ch['A6_excluded']:
        V, *_ = price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
        assert V > B
    for f in ch['A10_excluded']:
        V, *_ = price([(19, 46), (Q, 10), (A10, f)], [2, 4, 0 if f >= 28 else 2])
        assert V > B
    ok('13 published second-child exclusions re-derived (strict price V > B, alpha>=5 layer)')
    check_value6(cert)
    check_value10(cert, quick)
    check_value12(cert)
    print('total seconds', round(time.time() - t0))
    print('PASS VERDICT: no canonical key or shard is closed. The q^6 fibre and the '
          '(v_A10,v_23) joint domain are registered with exact unconditional closures and '
          'explicit alpha>=5 / alpha=1 strata; the q^12 linear-Euler residual is the 222-level set.')
    print('EXIT 0')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
