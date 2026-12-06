"""Full local child-axis covers under individual still-open h42 leaves."""
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
F = HERE.parents[1] / 'Continuation' / 'F'
sys.path.insert(0, str(F))


def fifth():
    from H42DoubleTails import K, setup
    r, s, h, p = setup()
    assert p == 11514856938241 and 5 in K.H.F.E.split(r, p)
    r[p] = 5
    fs = (2, 3, 7, 113, 163, 3433, 21757, 2120207, 10073463853, 13162496261765797, 12462616249229936551)
    assert prod(fs) == K.H.F.R.C.sigma(p, 5)
    assert all(K.H.O.owner_registry()(q) for q in fs)
    q = fs[-1]
    scope = [*s, p, 5]
    ax = K.Z.exact_split(r, q, list(range(2, 23, 2)))
    leaves = [K.Z.close_leaf({**r, q: e}, [*scope, q, e], (*h, *fs)) for e in ax['spectrum']]
    assert all(v['closed'] for v in leaves)
    return dict(scope=scope, split=ax, leaves=leaves, closed=True)


def sextic():
    from H42TenUpper import K
    from H26Nested import F as OUTPUTS
    from H26LowerAxes import CASES, SQUARES
    K.H.setup()
    r = K.seed(42)
    p, q = 2879327920921, 854308671269
    assert p == K.H.F.P and 10 in K.H.F.E.split(r, p)
    r[p] = 10
    K.Z.exact_split(r, q, K.H.F.E.split(r, q))
    assert 6 in K.H.F.E.split(r, q)
    r[q] = 6
    s = [12, 42, p, 10, q, 6]
    stock = K.H.O.owner_registry()
    extra = K.H.registry(tuple(F / n for n in ('H26Primes.json', 'H26LowerPrimes.json', 'H26DeepPrimes.json')))
    K.H.O.owner_registry = lambda: lambda n: stock(n) or extra(n)
    fs, ff, gg = OUTPUTS[6], CASES['six2'][-1], SQUARES['six2']
    t, v = fs[-1], ff[-1]
    assert all(K.H.O.owner_registry()(n) for n in (*fs, *ff, *gg))
    assert prod(fs) == K.H.F.R.C.sigma(q, 6)
    assert prod(ff) == K.H.F.R.C.sigma(t, 2)
    assert prod(gg) == K.H.F.R.C.sigma(v, 2)
    h = (*K.H.F.HINTS, 11, 2663, q, *fs)
    ax = K.Z.exact_split(r, t, [2, 4, 6])
    w, ss = {**r, t: 2}, [*s, t, 2]
    sub = K.Z.exact_split(w, v, [2, 4])
    low = [K.Z.close_leaf({**w, v: j}, [*ss, v, j], (*h, *ff, *gg)) for j in sub['spectrum']]
    leaves = [dict(scope=ss, split=sub, leaves=low, closed=all(k['closed'] for k in low))]
    leaves += [K.Z.close_leaf({**r, t: e}, [*s, t, e], h) for e in ax['spectrum'] if e != 2]
    assert all(k['closed'] for k in leaves)
    return dict(scope=s, split=ax, leaves=leaves, closed=True)


def eighth():
    from H42TenUpper import K
    import FactorAxes as A
    from H26LowerAxes import CASES, SQUARES
    K.H.setup()
    r = K.seed(42)
    p, q = 2879327920921, 854308671269
    assert p == K.H.F.P and 10 in K.H.F.E.split(r, p)
    r[p] = 10
    K.Z.exact_split(r, q, K.H.F.E.split(r, q))
    assert 8 in K.H.F.E.split(r, q)
    r[q] = 8
    s = [12, 42, p, 10, q, 8]
    stock = K.H.O.owner_registry()
    certs = ('H26Primes.json', 'H26DescPrimes.json', 'H26LowerPrimes.json', 'H26DeepPrimes.json')
    extra = K.H.registry(tuple(F / n for n in certs))
    def auth(n):
        return stock(n) or extra(n) or (str(n) in A.PRIME_BOOK and A.verify_prime(n, A.PRIME_BOOK, stock))
    K.H.O.owner_registry = lambda: auth
    fs = (7, 19, 646981, 4024507, 40043070799, 11149804207, A.H26_EIGHT_FACTOR, A.H26_EIGHT_OWNER)
    assert prod(fs) == K.H.F.R.C.sigma(q, 8) and all(auth(n) for n in fs)
    h = (*K.H.F.HINTS, 11, 2663, q, *fs)
    t = fs[-1]
    ax = K.Z.exact_split(r, t, [2, 4, 6, 8])
    leaves = []
    for e in ax['spectrum']:
        w, ss = {**r, t: e}, [*s, t, e]
        if e in (2, 4):
            key = {2: 'eight2', 4: 'eight4'}[e]
            ff, gg = CASES[key][-1], SQUARES[key]
            v = ff[-1]
            assert prod(ff) == K.H.F.R.C.sigma(t, e)
            assert prod(gg) == K.H.F.R.C.sigma(v, 2)
            assert all(auth(n) for n in (*ff, *gg))
            sub = K.Z.exact_split(w, v, {2: [1, 2, 4, 5], 4: [2]}[e])
            low = [K.Z.close_leaf({**w, v: j}, [*ss, v, j], (*h, *ff, *gg)) for j in sub['spectrum']]
            leaves.append(dict(scope=ss, split=sub, leaves=low, closed=all(k['closed'] for k in low)))
        else:
            leaves.append(K.Z.close_leaf(w, ss, h))
    assert all(k['closed'] for k in leaves)
    return dict(scope=s, split=ax, leaves=leaves, closed=True)


def quartic():
    from H42TenUpper import K
    from H52FourthPlan import FACT, RFACT
    from FactorAxes import verify_prime
    K.H.setup()
    r = K.seed(42)
    p, q, u = 2879327920921, 854308671269, 2381199103376877204150795161
    assert p == K.H.F.P and 10 in K.H.F.E.split(r, p)
    r[p] = 10
    K.Z.exact_split(r, q, K.H.F.E.split(r, q))
    assert 4 in K.H.F.E.split(r, q)
    r[q] = 4
    s = [12, 42, p, 10, q, 4]
    stock = K.H.O.owner_registry()
    reg = K.H.registry((F.parents[1] / 'F' / 'H78V4Registry.json', F.parent / 'B' / 'H52P4Primes.json'))
    v = 3834570250630255311991
    assert verify_prime(v, {str(v): [(38662277, 1, 2), (198310799, 1, 2)]}, stock)
    def auth(n):
        return n == v or stock(n) or reg(n)
    K.H.O.owner_registry = lambda: auth
    fs = (11, 181, 241, 1151, 405041871821, u)
    assert prod(fs) == K.H.F.R.C.sigma(q, 4) and all(auth(n) for n in fs)
    h = (*K.H.F.HINTS, 11, 2663, q, *fs)
    ax = K.Z.exact_split(r, u, [1, 2, 4, 5, 6, 8, 9, 10, 12, 13])
    leaves = []
    for e in ax['spectrum']:
        w, ss = {**r, u: e}, [*s, u, e]
        if e in (1, 2):
            ff = (2, 3, 3, 34499, v) if e == 1 else FACT
            assert prod(ff) == K.H.F.R.C.sigma(u, e) and all(auth(n) for n in ff)
            t = ff[-1]
            sub = K.Z.exact_split(w, t, {1: [2, 4, 6, 8, 10, 12, 14],
                                         2: [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 17]}[e])
            low = []
            for j in sub['spectrum']:
                gg = RFACT.get(j, ()) if e == 2 else ()
                assert K.H.F.R.C.sigma(t, j) % prod(gg) == 0 and all(auth(n) for n in gg)
                low.append(K.Z.close_leaf({**w, t: j}, [*ss, t, j], (*h, *ff, *gg)))
            leaves.append(dict(scope=ss, split=sub, leaves=low, closed=all(k['closed'] for k in low)))
        else:
            leaves.append(K.Z.close_leaf(w, ss, h))
    assert all(k['closed'] for k in leaves)
    return dict(scope=s, split=ax, leaves=leaves, closed=True)


def double_eighth():
    from H42DoubleTails import K, setup
    from FactorAxes import verify_prime
    r, s, h, p = setup()
    assert p == 11514856938241 and 8 in K.H.F.E.split(r, p)
    r[p] = 8
    t = 323294721296226504117988453730741543857491605100961208533650343
    u = 17591398481675182507236285435343429309908129562572706961239
    book = {str(t): [(u, 1, 2)], str(u): [(57806206268539627, 1, 2), (567530499449, 1, 2), (37691, 1, 2)]}
    stock = K.H.O.owner_registry()
    assert verify_prime(t, book, stock)
    K.H.O.owner_registry = lambda: lambda q: q == t or stock(q)
    fs = (3, 3, 37, 163, 21757, 279883, 232088257, 12462616249229936551, t)
    assert prod(fs) == K.H.F.R.C.sigma(p, 8) and all(K.H.O.owner_registry()(q) for q in fs)
    scope = [*s, p, 8]
    ax = K.Z.exact_split(r, t, [2, 4, 6])
    leaves = [K.Z.close_leaf({**r, t: e}, [*scope, t, e], (*h, *fs)) for e in ax['spectrum']]
    assert all(v['closed'] and v['why'] == 'abundance' for v in leaves)
    return dict(scope=scope, split=ax, leaves=leaves, closed=True)


def deep_cut():
    from H42DoubleTails import K, setup
    r, s, h, p = setup()
    q, t = 12462616249229936551, 353921
    fs = (3, 163, 21757, q)
    assert p == 11514856938241 and 2 in K.H.F.E.split(r, p)
    assert prod(fs) == K.H.F.R.C.sigma(p, 2) and all(K.H.O.owner_registry()(v) for v in fs)
    r[p] = 2
    assert 6 in K.H.F.E.split(r, q)
    r[q] = 6
    extra = 100996803461
    assert K.H.F.R.C.sigma(q, 6) % (t * extra) == 0
    assert all(K.H.O.owner_registry()(v) for v in (t, extra))
    scope = [*s, p, 2, q, 6]
    ax = K.Z.exact_split(r, t, K.H.F.E.split(r, t))
    assert len(ax['spectrum']) == 47
    remain = []
    excluded = ax['spectrum'][:]
    from FactorAxes import verify_prime
    u = 1581082263053439987958138393
    v = 10200354309440858381983
    book = {str(u): [(101737248853, 1, 2), (2984032176133, 1, 2)],
            str(v): [(844469, 1, 2), (100996803461, 1, 2)]}
    stock = K.H.O.owner_registry()
    assert all(verify_prime(n, book, stock) for n in (u, v))
    K.H.O.owner_registry = lambda: lambda n: n in (u, v) or stock(n)
    ff = (7, 239, 743, u)
    assert prod(ff) == K.H.F.R.C.sigma(t, 6) and all(K.H.O.owner_registry()(v) for v in ff)
    leaves = []
    for e in excluded:
        w, ss = {**r, t: e}, [*scope, t, e]
        if e == 6:
            sub = K.Z.exact_split(w, u, [1, 2, 4, 5, 6, 8, 9, 10, 12])
            low = [K.Z.close_leaf({**w, u: j}, [*ss, u, j], (*h, *fs, t, extra, *ff)) for j in sub['spectrum']]
            leaves.append(dict(scope=ss, split=sub, leaves=low, closed=all(k['closed'] for k in low)))
        elif e in (10, 12):
            gg = (859, 991, 17810108713) if e == 10 else ()
            assert K.H.F.R.C.sigma(t, e) % prod(gg) == 0 and all(K.H.O.owner_registry()(n) for n in gg)
            vv = (2, 3, 31, 643, 844469)
            assert prod(vv) == extra + 1 and all(K.H.O.owner_registry()(n) for n in vv)
            assert K.H.F.R.C.sigma(extra, 2) == v
            sub = K.Z.exact_split(w, extra, [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 17, 18, 20, 21, 22, 24, 25, 26])
            low = []
            for j in sub['spectrum']:
                ww, sw = {**w, extra: j}, [*ss, extra, j]
                hh = (*h, *fs, t, extra, *gg)
                if j == 2:
                    sub2 = K.Z.exact_split(ww, v, [2, 4, 6, 8, 10, 12])
                    kids = [K.Z.close_leaf({**ww, v: k}, [*sw, v, k], (*hh, v)) for k in sub2['spectrum']]
                    low.append(dict(scope=sw, split=sub2, leaves=kids, closed=all(k['closed'] for k in kids)))
                else:
                    hint = {1: vv, 4: (5, 11, 151), 6: (7, 701, 1933), 8: (991,)}.get(j, ())
                    assert K.H.F.R.C.sigma(extra, j) % prod(hint) == 0
                    assert all(K.H.O.owner_registry()(n) for n in hint)
                    low.append(K.Z.close_leaf(ww, sw, (*hh, *hint)))
            leaves.append(dict(scope=ss, split=sub, leaves=low, closed=all(k['closed'] for k in low)))
        else:
            leaves.append(K.Z.close_leaf(w, ss, (*h, *fs, t)))
    assert all(v['closed'] for v in leaves)
    return dict(scope=scope, split=ax, leaves=leaves, excluded=excluded, remaining=remain, closed=True)


def euler_low_cut():
    from H42DoubleTails import K, setup
    r, s, h, p = setup()
    assert p == 11514856938241 and 1 in K.H.F.E.split(r, p)
    r[p] = 1
    fs = (2, 7, 113, 3433, 2120207)
    assert prod(fs) == K.H.F.R.C.sigma(p, 1) and all(K.H.O.owner_registry()(n) for n in fs)
    q = fs[-1]
    scope = [*s, p, 1]
    ax = K.Z.exact_split(r, q, list(range(2, 73, 2)))
    remaining = [2]
    excluded = [e for e in ax['spectrum'] if e not in remaining]
    from FactorAxes import verify_prime
    v = 216017221579437954691210880199934669589955214210795201557509231
    a = 51915855614152830568405528921319621677157164627
    q6 = 32119814678759283515360903637889
    q62 = 5132570448086703874590839783745973625620156125427
    b = 21257252428560497653
    book = {str(v): [(4011405287, 1, 2), (a, 1, 2)],
            str(a): [(378728827, 1, 2), (10605253097, 1, 2), (3952656487714217, 1, 2)],
            str(q6): [(8384209, 1, 2), (345172976700989291, 1, 2)],
            str(q62): [(n, 1, 2) for n in (65371, 402917790281, 1527829765757, b)],
            str(b): [(104202217787061263, 1, 2)]}
    stock = K.H.O.owner_registry()
    assert all(verify_prime(n, book, stock) for n in (v, q6, q62))
    K.H.O.owner_registry = lambda: lambda n: n in (v, q6, q62) or stock(n)
    fact = {4: (71, 72661, 126998251, 30842942321), 6: (2828113, q6),
            8: (19, 19, 37, 43, 3217, 3335707, 4457413, 32496547, 425663732971, 1074541609),
            12: (38198912351471, v)}
    leaves = []
    for e in excluded:
        w, ss = {**r, q: e}, [*scope, q, e]
        if e in fact:
            ff = fact[e]
            assert prod(ff) == K.H.F.R.C.sigma(q, e) and all(K.H.O.owner_registry()(n) for n in ff)
            t = max(ff)
            sub = K.Z.exact_split(w, t, list(range(2, {4: 43, 6: 15, 8: 37, 12: 7}[e], 2)))
            low = []
            for j in sub['spectrum']:
                ww, sw, hh = {**w, t: j}, [*ss, t, j], (*h, *fs, *ff)
                if (e, j) == (6, 2):
                    gg = (3, 3163, 21183157537, q62)
                    assert prod(gg) == K.H.F.R.C.sigma(t, j) and all(K.H.O.owner_registry()(n) for n in gg)
                    sub2 = K.Z.exact_split(ww, q62, [2, 4, 6, 8])
                    kids = [K.Z.close_leaf({**ww, q62: k}, [*sw, q62, k], (*hh, *gg)) for k in sub2['spectrum']]
                    low.append(dict(scope=sw, split=sub2, leaves=kids, closed=all(k['closed'] for k in kids)))
                else:
                    low.append(K.Z.close_leaf(ww, sw, hh))
            leaves.append(dict(scope=ss, split=sub, leaves=low, closed=all(k['closed'] for k in low)))
        else:
            leaves.append(K.Z.close_leaf(w, ss, (*h, *fs)))
    assert all(v['closed'] for v in leaves)
    return dict(scope=scope, split=ax, leaves=leaves, excluded=excluded, remaining=remaining, closed=False)


def ten_square_cut():
    from H42TenUpper import K
    K.H.setup()
    r = K.seed(42)
    p, q = 2879327920921, 854308671269
    assert p == K.H.F.P and 10 in K.H.F.E.split(r, p)
    r[p] = 10
    K.Z.exact_split(r, q, K.H.F.E.split(r, q))
    assert 2 in K.H.F.E.split(r, q)
    r[q] = 2
    fs = (7, 646981, 4024507, 40043070799)
    assert prod(fs) == K.H.F.R.C.sigma(q, 2) and all(K.H.O.owner_registry()(n) for n in fs)
    t = fs[-1]
    scope = [12, 42, p, 10, q, 2]
    ax = K.Z.exact_split(r, t, list(range(2, 35, 2)))
    remaining = [2, 4, 6, 8, 10, 12]
    excluded = [e for e in ax['spectrum'] if e not in remaining]
    h = (*K.H.F.HINTS, 11, 2663, q, *fs)
    leaves = [K.Z.close_leaf({**r, t: e}, [*scope, t, e], h) for e in excluded]
    assert all(v['closed'] for v in leaves)
    return dict(scope=scope, split=ax, leaves=leaves, excluded=excluded, remaining=remaining, closed=False)


if __name__ == '__main__':
    assert __debug__ and len(sys.argv) == 2
    modes = {'fifth': fifth, 'sextic': sextic, 'eighth': eighth, 'double-eighth': double_eighth, 'quartic': quartic,
             'deep-cut': deep_cut, 'euler-low-cut': euler_low_cut, 'ten-square-cut': ten_square_cut}
    print(json.dumps(modes[sys.argv[1]](), sort_keys=True))
