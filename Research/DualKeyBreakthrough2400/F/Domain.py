"""(19,46) F packet builder: residual domains of the three first values.

Writes Certificate.json.  This builder only assembles frozen/reviewed data and the
new Compose.Forest replay (Forest238.json) / joint direct domain (Value10Direct.json
or the heavier Value10.json if present); every asserted inequality is re-derived by
Verify.py with the reviewed kernels.

Stratification (reviewer v's scope note):
  * unconditional: Compose.Forest lower bounds (its optional-Euler variant covers a
    linear alpha=1 Euler) and exact-prefix direct contradictions;
  * alpha>=5: the integer weighted price V > 10^2400, which the reviewed
    TenNext/Proof46 packet states excludes only Euler exponents >= 5;
  * alpha=1 (linear Euler): registered as an open stratum, except where an
    unconditional forest closure already applies.
No probable prime and no unproved factorisation is used.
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
BASELINE = '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'
OVERNIGHT = REPO / 'Research/AstraFinalAfternoon2400/Overnight1946/Certificate.json'


def load_book():
    b = BOOK.read_bytes()
    assert hashlib.sha256(b).hexdigest() == BOOK_SHA
    return json.loads(gzip.decompress(b))['ecpp']


def prove(n, book):
    if n < 2**64:
        assert pc.prime64(n)
        return 'prime64'
    assert str(n) in book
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


def phi_q(k):
    return (Q**(k + 1) - 1) // (Q - 1)


def value6():
    pairs = [(f, g) for f in range(2, 29, 2) for g in range(2, 35, 2)]
    ov = json.loads(OVERNIGHT.read_bytes())
    pe = [[r['f'], r['g']] for r in ov['joint_exclusions']]
    assert all(r['weights'] == [1, 2, 1, 1] for r in ov['joint_exclusions'])
    assert len(pairs) == 238 and len(pe) == 81
    assert ov['counts']['joint_pairs_total'] == 238 and ov['counts']['joint_remaining'] == 157
    forest = json.loads((HERE / 'Forest238.json').read_bytes())
    assert len(forest) == 238
    closed = sorted([list(map(int, k.split(','))) for k, v in forest.items() if v[0] == 'closed'])
    opened = sorted([list(map(int, k.split(','))) for k, v in forest.items() if v[0] == 'open'])
    direct = sorted([list(map(int, k.split(','))) for k, v in forest.items() if v[0] == 'direct'])
    pe_set = {tuple(x) for x in pe}
    open_uncond = {tuple(x) for x in opened}
    return {'parent_pairs': 238, 'weight_vector': [1, 2, 1, 1],
            'price_excluded_alpha_ge_5': pe,
            'forest': forest,
            'forest_closed': len(closed), 'forest_open': len(opened),
            'direct_excluded': direct,
            'unconditional_closed_count': len(closed) + len(direct),
            'unconditional_open': opened,
            'open_with_alpha_ge_5_removed': sorted([list(x) for x in (open_uncond - pe_set)]),
            'note': 'Compose.Forest lower bounds and direct exact-prefix contradictions are '
                    'unconditional (the forest optional-Euler variant covers a linear '
                    'alpha=1 Euler). The old 157-cell domain is the alpha>=5-local parent; '
                    'the forest replay covers all 238 raw pairs.'}


def value10():
    f = HERE / 'Value10.json'
    if f.exists():
        v = json.loads(f.read_bytes())
        inc = {k: x for k, x in v['cells'].items() if x[0] == 'excluded'}
        res = {k: x for k, x in v['cells'].items() if x[0] == 'residual'}
        direct = {k: x for k, x in v['cells'].items() if x[0] in ('inner', 'size')}
        return {'A10_domain_raw': v['A10_domain_raw'], 'A10_overflow': v['A10_overflow'],
                'A10_domain_local_alpha_ge_5': v['A10_domain'],
                'p23_domain': v['p23_domain'], 'p23_overflow': v['p23_overflow'],
                'weight_vector': [1, 2, 1, 1],
                'price_excluded_alpha_ge_5': inc, 'price_residual': res,
                'direct_excluded_unconditional': direct,
                'counts': {'cells': len(inc) + len(res) + len(direct),
                           'price_excluded_alpha_ge_5': len(inc),
                           'residual': len(res), 'direct': len(direct)},
                'scope': 'local alpha>=5 parent: f in 2..20; parent f=22..36 only has the '
                         'published alpha>=5 price cut'}
    v = json.loads((HERE / 'Value10Direct.json').read_bytes())
    cells = v['cells']
    direct = {k: x for k, x in cells.items() if x != 'live'}
    live = {k: x for k, x in cells.items() if x == 'live'}
    assert len(direct) + len(live) == len(cells)
    return {'A10_domain_raw': v['A10_domain_raw'], 'A10_overflow': v['A10_overflow'],
            'A10_domain_local_alpha_ge_5': v['A10_domain_local_alpha_ge_5'],
            'p23_domain': v['p23_domain'], 'p23_overflow': v['p23_overflow'],
            'weight_vector': [1, 2, 1, 1],
            'direct_excluded_unconditional': direct,
            'residual_unconditional': live,
            'price_scan': 'not completed in this packet; alpha>=5 layer unscreened',
            'counts': {'cells': len(cells), 'direct': len(direct), 'residual': len(live)},
            'scope': 'joint (f,h) domain; f 2..20 is the alpha>=5-local parent range'}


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
            'inside_required': no_out,
            'stratification': 'alpha>=5 layer excluded by V>B (reviewed packet); 222 '
                              'levels are the linear Euler (alpha=1) necessary set'}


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
    assert F6 == [[43, 1], [71, 1]] and F10 == [[23, 1]] and F12 == []
    l6, o6 = dom(6, A6)
    lD, oD = dom(6, D)
    l10, o10 = dom(10, A10)
    l23, o23 = dom(10, 23)
    assert l6 == list(range(2, 39, 2)) and o6 == 78
    assert len(lD) == 41 and oD == 110
    assert l10 == list(range(2, 37, 2)) and o10 == 76
    assert len(l23) == 213 and o23 == 856
    cert = {'baseline': BASELINE, 'book_sha256': BOOK_SHA,
            'q': str(Q), 'A6': str(A6), 'A10': str(A10), 'D': str(D),
            'forced': {'sigma_q6': F6, 'sigma_q10': F10, 'sigma_q12': F12},
            'reviewed_parent': {
                'value6': {'A6_domain': l6, 'D_domain': lD, 'parent_pairs': len(l6) * len(lD)},
                'value10': {'A10_domain_raw': l10, 'p23_domain': l23,
                            'parent_cells': len(l10) * len(l23)}},
            'value6': value6(), 'value10': value10(), 'value12': value12()}
    ch6, ch10 = [], []
    for f in range(30, 39, 2):
        V, *_ = price([(19, 46), (Q, 6), (A6, f)], [2, 4, 2])
        assert V > B
        ch6.append(f)
    for f in range(22, 37, 2):
        V, *_ = price([(19, 46), (Q, 10), (A10, f)], [2, 4, 0 if f >= 28 else 2])
        assert V > B
        ch10.append(f)
    cert['published_children_alpha_ge_5'] = {'A6_excluded': ch6, 'A10_excluded': ch10}
    (HERE / 'Certificate.json').write_text(json.dumps(cert, indent=1))
    v6 = cert['value6']; v10 = cert['value10']
    print('certificate written; seconds', round(time.time() - t0))
    print('value6: forest closed', v6['forest_closed'], '/ open', v6['forest_open'],
          '/ direct', len(v6['direct_excluded']),
          '; unconditional closed', v6['unconditional_closed_count'],
          '; price(alpha>=5) excluded', len(v6['price_excluded_alpha_ge_5']))
    print('value10:', v10['counts'], v10.get('price_scan', 'price strata present'))
    print('value12:', len(cert['value12']['pairs']), 'linear levels')


if __name__ == '__main__':
    main()
