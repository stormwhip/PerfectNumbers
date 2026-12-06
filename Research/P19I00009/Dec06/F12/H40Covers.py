"""Cold complete H40 branches v854308671269 in {6,8,10}."""
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
F = HERE.parents[1] / 'Continuation' / 'F'
sys.path.insert(0, str(F))
from H42DoubleTails import K
from H26Nested import F as F0
from FactorAxes import PRIME_BOOK, verify_prime, H26_EIGHT_FACTOR, H26_EIGHT_OWNER
from H26LowerAxes import CASES, SQUARES

P = 854308671269
OUTPUT = {**F0, 8: (7, 19, 646981, 4024507, 40043070799, 11149804207, H26_EIGHT_FACTOR, H26_EIGHT_OWNER)}
SPECTRA = {6: [2, 4, 6, 8], 8: [2, 4, 6, 8, 10], 10: [1, 2, 4]}
SUBS = {(6, 2): ('six2', [2, 4, 6]), (8, 2): ('eight2', [1, 2, 4, 5, 6]), (8, 4): ('eight4', [2, 4])}


def check(e):
    assert __debug__ and e in SPECTRA
    K.H.setup()
    stock = K.H.O.owner_registry()
    extra = K.H.registry(tuple(F / n for n in ('H26Primes.json', 'H26DescPrimes.json', 'H26LowerPrimes.json', 'H26DeepPrimes.json')))
    def auth(q):
        return stock(q) or extra(q) or (str(q) in PRIME_BOOK and verify_prime(q, PRIME_BOOK, stock))
    K.H.O.owner_registry = lambda: auth
    r = K.seed(40)
    assert e in K.H.F.E.split(r, P)
    r[P] = e
    s = [12, 40, P, e]
    fs = OUTPUT[e]
    assert prod(fs) == K.H.F.R.C.sigma(P, e) and all(auth(p) for p in fs)
    q = fs[-1]
    ax = K.Z.exact_split(r, q, SPECTRA[e])
    hints = (*K.H.F.HINTS, *fs)
    leaves = []
    for j in ax['spectrum']:
        w, path = {**r, q: j}, [*s, q, j]
        if (e, j) in SUBS:
            tag, spec = SUBS[e, j]
            gg = CASES[tag][-1]
            t = gg[-1]
            assert prod(gg) == K.H.F.R.C.sigma(q, j)
            hh = SQUARES[tag]
            assert prod(hh) == K.H.F.R.C.sigma(t, 2)
            assert all(auth(p) for p in (*gg, *hh))
            sub = K.Z.exact_split(w, t, spec)
            kids = [K.Z.close_leaf({**w, t: k}, [*path, t, k], (*hints, *gg, *hh)) for k in spec]
            leaves.append(dict(scope=path, split=sub, leaves=kids, closed=all(z['closed'] for z in kids)))
        else:
            leaves.append(K.Z.close_leaf(w, path, hints))
    assert all(z['closed'] for z in leaves)
    return dict(scope=s, split=ax, leaves=leaves, closed=True)


def quartic_linear():
    assert __debug__
    K.H.setup()
    r = K.seed(40)
    u, q = 2381199103376877204150795161, 3834570250630255311991
    fs, gg = (11, 181, 241, 1151, 405041871821, u), (2, 3, 3, 34499, q)
    stock = K.H.O.owner_registry()
    extra = K.H.registry((F.parents[1] / 'F' / 'H78V4Registry.json',))
    assert verify_prime(q, {str(q): [(38662277, 1, 2), (198310799, 1, 2)]}, stock)
    def auth(n):
        return n == q or stock(n) or extra(n)
    K.H.O.owner_registry = lambda: auth
    assert 4 in K.H.F.E.split(r, P)
    r[P] = 4
    assert 1 in K.H.F.E.split(r, u)
    r[u] = 1
    assert prod(fs) == K.H.F.R.C.sigma(P, 4) and all(auth(n) for n in fs)
    assert prod(gg) == K.H.F.R.C.sigma(u, 1) and all(auth(n) for n in gg)
    s = [12, 40, P, 4, u, 1]
    ax = K.Z.exact_split(r, q, list(range(2, 21, 2)))
    leaves = [K.Z.close_leaf({**r, q: e}, [*s, q, e], (*K.H.F.HINTS, *fs, *gg)) for e in ax['spectrum']]
    assert all(z['closed'] for z in leaves)
    return dict(scope=s, split=ax, leaves=leaves, closed=True)


def direct():
    assert __debug__
    K.H.setup()
    parent = {1: (28476955709, (2, 3, 5, 28476955709)),
              12: (25745632823, (13, 25745632823)), 16: (17970716453, ())}
    children = {1: {4: (11, 2706355961), 10: (23, 199, 13729, 3478883), 18: (), 22: (73582981,), 30: ()},
                12: {16: (103, 1669163), 18: ()},
                16: {1: (2, 3, 23, 73, 359, 4969), 12: (13,), 16: ()}}
    leaves = []
    for e, js in children.items():
        q, fs = parent[e]
        r = K.seed(40)
        assert e in K.H.F.E.split(r, P)
        assert K.H.F.R.C.sigma(P, e) % prod(fs) == 0
        r[P] = e
        for j, gg in js.items():
            assert j in K.H.F.E.split(r, q)
            assert K.H.F.R.C.sigma(q, j) % prod(gg) == 0
            assert all(K.H.O.owner_registry()(n) for n in (*fs, *gg))
            s = [12, 40, P, e, q, j]
            leaves.append(K.Z.close_leaf({**r, q: j}, s, (*K.H.F.HINTS, *fs, *gg)))
    assert all(z['closed'] for z in leaves)
    return leaves


def p16_last():
    K.H.setup()
    r = K.seed(40)
    q, u = 17970716453, 2658631688650753
    for p, e in ((P, 16), (q, 2)):
        assert e in K.H.F.E.split(r, p)
        r[p] = e
    spectrum = K.H.F.E.split(r, u)
    assert {4, 10} <= set(spectrum)
    out = [K.Z.close_leaf({**r, u: e}, [12, 40, P, 16, q, 2, u, e], K.H.F.HINTS) for e in (4, 10)]
    assert all(z['closed'] and z['why'] == 'carrier_3' for z in out)
    return out


def p1_last():
    K.H.setup()
    p, q, u = P, 28476955709, 17970716453
    r = K.seed(40)
    for t, e in ((p, 1), (q, 12)):
        assert e in K.H.F.E.split(r, t)
        r[t] = e
    assert {2, 4} <= set(K.H.F.E.split(r, u))
    hints = (*K.H.F.HINTS, 79, 2003, 7, 37, 67, 2658631688650753, 41, 1056041622061)
    out = [K.Z.close_leaf({**r, u: e}, [12, 40, p, 1, q, 12, u, e], hints) for e in (2, 4)]
    assert [z['why'] for z in out] == ['abundance', 'fixed_euler'] and all(z['closed'] for z in out)
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    fixed = {'quartic-linear': quartic_linear, 'direct': direct, 'p16-last': p16_last, 'p1-last': p1_last}
    z = fixed[mode]() if mode in fixed else check(int(mode))
    print(json.dumps(z, sort_keys=True))
