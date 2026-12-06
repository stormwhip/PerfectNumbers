"""Cover the last two P-heights under h8 and primary height 28."""
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
F = HERE.parents[1] / 'Continuation' / 'F'
sys.path.insert(0, str(F))
from H42DoubleTails import K
from H26Nested import F as P_FACTORS


def check():
    assert __debug__
    K.H.setup()
    r = K.seed(8)
    a, p, q = 101704394863, 854308671269, 2381199103376877204150795161
    stock = K.H.O.owner_registry()
    extra = K.H.registry((F / 'H26Primes.json', F.parents[1] / 'F' / 'H78V4Registry.json'))
    def auth(n):
        return stock(n) or extra(n)
    K.H.O.owner_registry = lambda: auth
    assert 28 in K.H.F.E.split(r, a)
    r[a] = 28
    assert {4, 10} <= set(K.H.F.E.split(r, p))
    out = []
    for e, factors, spec in [(4, (11, 181, 241, 1151, 405041871821, q), [1, 2, 4, 5, 6, 8, 9, 10, 12]),
                               (10, P_FACTORS[10], [1, 2])]:
        w = {**r, p: e}
        s = [12, 8, a, 28, p, e]
        t = factors[-1]
        assert prod(factors) == K.H.F.R.C.sigma(p, e) and all(auth(n) for n in factors)
        ax = K.Z.exact_split(w, t, spec)
        leaves = [K.Z.close_leaf({**w, t: j}, [*s, t, j], (*K.H.F.HINTS, *factors)) for j in ax['spectrum']]
        assert all(z['closed'] for z in leaves)
        out.append(dict(scope=s, split=ax, leaves=leaves, closed=True))
    return out


def decic_linear():
    K.H.setup()
    a, p = 101704394863, 854308671269
    r = K.seed(8)
    assert 10 in K.H.F.E.split(r, a)
    r[a] = 10
    assert 1 in K.H.F.E.split(r, p)
    r[p] = 1
    s = [12, 8, a, 10, p, 1]
    z = K.Z.close_leaf(r, s, (*K.H.F.HINTS, 227393, 1781363, 72226309))
    assert z['scope'] == s and z['closed'] and z['why'] == 'abundance'
    return z


if __name__ == '__main__':
    if sys.argv[1:] == ['decic-linear']:
        print(json.dumps(decic_linear(), sort_keys=True))
    else:
        assert not sys.argv[1:]
        print(json.dumps(check(), sort_keys=True))
