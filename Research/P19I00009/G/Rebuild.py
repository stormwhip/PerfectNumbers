"""Independent exact-domain reconstruction for the frozen P19 singleton.

Only certificate coordinates are removed; published residuals are comparators.
The optional --h6 argument attaches an actual cold UnionH6.py output JSON line.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import gzip
import json
from math import gcd, prod
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
N = R / 'Dec04Frontier2400/Root1930'
P = N / 'Paired'
B = 10**2400
A = 43534329360652033
Q = {1: 48837672001, 2: 1517447385988826624856071573502814124388188817307601190223067900871037679977,
     12: 130027, 18: 42409}
sys.path.insert(0, str(R / 'ProofTreeV22'))
from BigPrime import PrimeRegistry, prime64
from Verify import verify_summary


def value(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def vp(n, p):
    assert n > 0 and p > 1
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


T = sigma(19, 30)


@cache
def arithmetic(rows):
    assert len(dict(rows)) == len(rows)
    x = prod(p**e for p, e in rows)
    out = prod(sigma(p, e) for p, e in rows)
    odd = out // (out & -out)
    euler = [(p, e) for p, e in rows if e % 2]
    legal = (len(euler) <= 1 and all(p % 4 == e % 4 == 1 for p, e in euler)
             and all(e > 0 and odd % p**(e + 1) for p, e in rows))
    d = odd
    for p, _ in rows:
        d //= p**vp(d, p)
    if legal:
        assert d == odd // gcd(odd, x)
    return x, out, d, legal and out <= 2*x and x*d <= B


def add(rows, p, e):
    return tuple(sorted((*rows, (p, e))))


def split(rows, p):
    x, _, d, live = arithmetic(rows)
    c = vp(d, p)
    assert live and c > 0 and p not in dict(rows)
    prepaid = x*d
    e = c
    heights = []
    while prepaid <= B:
        if arithmetic(add(rows, p, e))[3]:
            heights.append(e)
        prepaid *= p
        e += 1
    assert prepaid // p <= B < prepaid
    return heights, e, c


def seed(rows):
    return 'V22SEED1\nbound 2400\n' + ''.join(f'exact {p} {e}\n' for p, e in rows)


def registry(*packets):
    paths = {N/'Registry.json', *(N.glob('F2H*/*Registry.json')),
             *(N.glob('F2H8/Satellite/*Registry.json')), N/'F2H8/Satellite/U10Owners.json',
             P/'UsedOwners.json', P/'H1Owners.json', P/'Registry.json', P/'C2Registry.json'}
    chains = {}
    for path in sorted(paths):
        chains.update(value(path)['ecpp'])
    for packet in packets:
        chains.update(packet['ecpp'])

    @cache
    def is_prime(p):
        return prime64(p) if p < 2**64 else str(p) in chains and PrimeRegistry({str(p): chains[str(p)]})(p)

    return is_prime


def f1_order(reg):
    r = 327689
    rows = ((19, 30), (T, 1))
    x, out, _, live = arithmetic(rows)
    assert live and all(reg(p) for p in (19, T, r, 40961))
    assert r - 1 == 8*40961 and vp(out, r) == 1
    cap = B // x
    # Exact maximum ordinary length from cheapest permissible base 3.
    h, mass = 0, 1
    while mass*3 <= cap:
        h += 1
        mass *= 3
    ell = h + 1
    assert 3**h <= cap < 3**(h+1) and r > ell
    assert not any((r - 1) % d == 0 for d in range(3, ell + 1, 2))
    return {'receiver': r, 'incoming': 1, 'odd_divisor_limit': ell}


def seconds(reg):
    assert reg(T) and all(reg(q) for q in Q.values())
    first, tail, _ = split(((19, 30),), T)
    frozen = value(R/'Night2400/Fibers19x30.json.gz')
    assert frozen['pivot'] == T
    first_removed = set(map(int, frozen['cases']))
    assert first_removed <= set(first) and set(first) - first_removed == set(Q)
    raw = {f: split(((19, 30), (T, f)), q) for f, q in Q.items()}
    original = {(f, h) for f, (hs, _, _) in raw.items() for h in hs}
    assert (len(first), tail, len(first_removed)) == (23, 62, 19)
    assert [(len(hs), t) for hs, t, _ in raw.values()] == [(53,215), (11,31), (70,283), (80,213)]
    rem = original.copy()
    stages = []

    def cut(label, cells, count):
        nonlocal rem
        cells = set(cells)
        assert cells <= rem and len(cells) == count, (label, sorted(cells-rem), len(cells))
        rem -= cells
        stages.append([label, len(cells), len(rem)])

    def parse(names):
        return {tuple(map(int, s.split('_'))) for s in names}

    flash = value(R/'FlashOvernight2400/Keys1930/Coverage.json')
    cut('Flash', parse(flash['closed']), 37)
    for name, count in [('Certificates.json', 23), ('GrowthCertsV2.json', 12)]:
        cut(name, parse(value(R/'Dec02Frontier2400/NineteenDomains'/name)['30']['cells']), count)
    cut('original three-row native trees', parse(p.stem[1:] for p in (N/'Certificates').glob('*.v22')), 22)
    cut('original h8/h12 complete replacements', {(2,8), (2,12)}, 2)
    assert Counter(f for f, _ in rem) == {1:33, 2:5, 12:39, 18:41}
    price = {1:[78,88],12:[100,102,112],18:[33,37,60,66,70,72,78,84,88,100]}
    owners = {1:[66,72],18:[25,40,42,46,58]}
    trees = {1:[40],2:[1,2,4,10],12:[46],18:[37,84,100]}
    pairs = lambda table: {(f, h) for f, hs in table.items() for h in hs}
    assert pairs(price) & pairs(trees) == {(18,37), (18,84), (18,100)}
    assert not pairs(owners) & (pairs(price) | pairs(trees))
    cut('direct/price/owner union', pairs(price) | pairs(owners) | pairs(trees), 28)
    cut('split/forest/satellite certificates', {(12,96),(1,70),(18,54),(18,52),(18,36),(18,50),(18,30),
                                               (1,68),(1,62),(18,21),(12,80),(12,82)}, 12)
    order = f1_order(reg)
    cut('entire f1, projected once', {fh for fh in rem if fh[0] == 1}, 25)
    assert Counter(f for f, _ in rem) == {2:1,12:32,18:20} and (2,6) in rem
    return {'first_domain': first, 'first_tail': tail, 'firsts': sorted({f for f, _ in rem}),
            'second_raw': raw, 'second_history': stages, 'f1_order': order,
            'seconds': {f: sorted(h for g,h in rem if f == g) for f in sorted({f for f,h in rem})}}


def h6_original(grid=None):
    packet = value(P/'H6Grid.json.gz')
    reg = registry(packet)
    rows = ((19, 30), (T, 2), (Q[2], 6))
    assert all(reg(p) for p, _ in rows) and reg(A)
    ah, tail, incoming = split(rows, A)
    assert incoming == vp(sigma(Q[2], 6), A) == 1
    core = dict(rows)
    found = set()
    pivots = {}

    def observe(line, depth, st):
        ex = dict(st.exact)
        a = ex.pop(A)
        assert all(ex.pop(p) == e for p, e in core.items())
        assert len(ex) == 1 and not st.ban and not st.present and depth == 2 and a in ah
        p, e = ex.popitem()
        assert reg(p)
        if a not in pivots:
            pivots[a] = (p, split(add(rows, A, a), p))
        assert pivots[a][0] == p and e in pivots[a][1][0]
        assert (a, p, e) not in found
        found.add((a, p, e))

    tree = packet['tree']
    assert sha256(tree.encode()).hexdigest() == 'b0635a736f21a88ab42075156871a647f425f98cf22d3e132ee58646839f4dc2'
    if grid is None:
        vr = verify_summary(seed(rows), tree, registry=reg, collect_open=False, open_selector=observe)
        assert (vr.closed_leaves, vr.open_leaves) == (74820, 176)
    else:
        # Consume actual cold KCheck.py output to avoid verifying the same tree twice.
        assert (grid['closed'], grid['open'], grid['sha256']) == (74820,176,sha256(tree.encode()).hexdigest())
        assert (grid['first_domain'],grid['first_tail']) == (ah,tail)
        for a,(p,hs) in grid['remaining'].items():
            for e in hs:
                ex = add(add(rows,A,int(a)),p,e)
                from types import SimpleNamespace
                observe(0,2,SimpleNamespace(exact=ex,ban=(),present=()))
    assert len(found) == 176
    return found, {'anchor_domain': ah, 'anchor_tail': tail, 'pivots': pivots}


def h6_union(old, cold):
    overlay = value(P/'H6Overlay2.json.gz')
    piv = dict((a,p) for a,p,_ in old)
    native = set()
    for name in overlay['pairs']:
        a, e = map(int, re.fullmatch(r'KGe(\d+)x(\d+)', name).groups())
        native.add((a, piv[a], e))
    price = set(map(tuple, value(N/'LeadCells/ManyH6Cases.json')))
    extra = set(map(tuple, cold['axis_add']))  # positive, cold-verified certificates, not an input complement
    assert (len(native), len(price), len(native & price)) == (90, 44, 26)
    assert (native | price | extra) <= old and not extra & (native | price)
    left = old - native - price - extra
    assert left == set(map(tuple, cold['remaining']))  # comparator only after computing difference
    final_pair = (16, 187304926621, 2)  # exact original proof KGe16x2Bans, not its inner rows
    assert len(left) == 24 and final_pair in left
    left.remove(final_pair)
    assert Counter(a for a,_,_ in left) == {2:14,16:2,22:7}
    return sorted(left)


def main():
    assert __debug__
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--h6', type=Path, help='actual cold UnionH6.py 2 stdout; last line must be its JSON')
    p.add_argument('--grid', type=Path, help='optional actual cold KCheck.py stdout to avoid a second grid replay')
    a = p.parse_args()
    result = seconds(registry())
    if a.h6:
        last = lambda path: json.loads(path.read_text().splitlines()[-1])
        old, details = h6_original(last(a.grid) if a.grid else None)
        result['h6_original'] = details
        result['h6_triples'] = h6_union(old, last(a.h6))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
