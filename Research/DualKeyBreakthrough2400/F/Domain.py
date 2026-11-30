"""(19,46) F packet builder: exact residual domains of the three first values.

Writes Certificate.json.  Every number here is re-derived from frozen packets by
the reviewed kernels cited in Report.md; no probable prime and no unproved
factorisation is used.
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
from Price46 import price, sig, B          # reviewed weighted-price kernel
from InteriorPrice import Interior          # reviewed interior Euler window
from Balance import lower                   # reviewed balanced-emitter bound
import PrimeCheck as pc                     # pure-integer ECPP level replay

Q = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
A10 = 4098026841288271
D = 1252106774386973
BOOK = REPO / 'Research/Night2400/C11/DeepLeaves.json.gz'
BOOK_SHA = 'ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b'
BASELINE = '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'


def load_book():
    b = BOOK.read_bytes()
    assert hashlib.sha256(b).hexdigest() == BOOK_SHA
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
    """Complete direct exponent domain of one next prime after 19^46 q^k."""
    P = [(19, 46), (Q, k)]
    S = prod(sig(p, e) for p, e in P)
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
            out.append((p, e))
    return out


def phi_q(k):
    return (Q**(k + 1) - 1) // (Q - 1)


def value6(book):
    """q^6 fibre: 238 raw pairs -> 81 price exclusions -> 157 cells -> 101/56 forest."""
    pairs = [(f, g) for f in range(2, 29, 2) for g in range(2, 35, 2)]
    excl = []
    for f, g in pairs:
        V, Qv, E, XC = price([(19, 46), (Q, 6), (A6, f), (D, g)], [1, 2, 1, 1])
        if V > B:
            excl.append([f, g])
    assert len(pairs) == 238 and len(excl) == 81
    import Other46 as O
    assert (O.q, O.g0, O.D) == (Q, A6, D)
    cells = O.dom46()
    assert len(cells) == 157
    status = {}
    for f, g in cells:
        k, d = O.ordinary(f, g)
        status['%d,%d' % (f, g)] = [k, d]
    closed = sum(1 for v in status.values() if v[0] == 'closed')
    opened = {k: v for k, v in status.items() if v[0] == 'open'}
    assert closed == 101 and len(opened) == 56
    return {'raw_pairs': 238, 'weight_vector': [1, 2, 1, 1], 'excluded': excl,
            'cells': status, 'closed': closed, 'open': opened}


def value10():
    v = json.loads((HERE / 'Value10.json').read_bytes())
    cells = v['cells']
    inc = {k: x for k, x in cells.items() if x[0] == 'excluded'}
    res = {k: x for k, x in cells.items() if x[0] == 'residual'}
    inner = {k: x for k, x in cells.items() if x[0] in ('inner', 'size')}
    return {'A10_domain_raw': v['A10_domain_raw'], 'A10_overflow': v['A10_overflow'],
            'A10_domain': v['A10_domain'], 'p23_domain': v['p23_domain'],
            'p23_overflow': v['p23_overflow'],
            'weight_vector': [1, 2, 1, 1],
            'excluded': inc, 'residual': res, 'direct': inner,
            'counts': {'excluded': len(inc), 'residual': len(res),
                       'direct': len(inner), 'cells': len(cells)}}


def value12():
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
    assert (price_fail, source_fail, remain) == (289, 53, 222)
    assert (outside, no_out) == (81, 141)
    return {'pairs': pairs, 'price_failers': price_fail,
            'source_failers': source_fail, 'outside_possible': outside,
            'inside_required': no_out}


def main():
    t0 = time.time()
    book = load_book()
    prove(Q, book); prove(A6, book); prove(A10, book); prove(D, book)
    assert Q % 4 == 1 and A6 % 4 == 3 and A10 % 4 == 3 and D % 4 == 1
    assert sig(Q, 6) % A6 == 0 and sig(Q, 10) % A10 == 0 and sig(Q, 6) % D == 0
    ps = primes_upto(10**6)
    F6 = small_factors(phi_q(6), ps)
    F10 = small_factors(phi_q(10), ps)
    F12 = small_factors(phi_q(12), ps)
    assert F6 == [(43, 1), (71, 1)] and F10 == [(23, 1)] and F12 == []
    cert = {'baseline': BASELINE, 'book_sha256': BOOK_SHA,
            'q': str(Q), 'A6': str(A6), 'A10': str(A10), 'D': str(D),
            'forced': {'sigma_q6': F6, 'sigma_q10': F10, 'sigma_q12': F12},
            'value6': value6(book), 'value10': value10(), 'value12': value12()}
    # published 13 second-child exclusions
    ch6, ch10 = [], []
    for f in range(30, 39, 2):
        V, *_ = price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
        assert V > B
        ch6.append(f)
    for f in range(22, 37, 2):
        V, *_ = price([(19, 46), (Q, 10), (A10, f)], [2, 4, 0 if f >= 28 else 2])
        assert V > B
        ch10.append(f)
    cert['published_children'] = {'A6_excluded': ch6, 'A10_excluded': ch10}
    (HERE / 'Certificate.json').write_text(json.dumps(cert, indent=1))
    print('certificate written; seconds', round(time.time() - t0))
    print('value6', cert['value6']['closed'], 'closed', len(cert['value6']['open']), 'open')
    print('value10', cert['value10']['counts'])
    print('value12', len(cert['value12']['pairs']), 'levels')


if __name__ == '__main__':
    assert __debug__
    main()
