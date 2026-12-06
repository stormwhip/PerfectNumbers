"""Cold exact forest check for two complete h42 residual subbranches."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
P19 = HERE.parents[1]
R = P19.parent
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400' / 'Overnight7ThirtyFour'), str(R / 'ProofTreeV22')]
from Recheck import C, exact_absence_bound
from BigPrime import PrimeRegistry

B = 10**2400
P, Q, U = 2879327920921, 58777774029199, 11514856938241
E = 2120207
S = [12, 42, P, 2, Q, 2, U]
A = [12, 42, P, 10, 854308671269, 2, 40043070799]
D = [*A, 2, 3531409562053]
W = 17927599992695293012731085413530644227188758717
DSET = [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 17, 18, 20, 21, 22, 24, 25, 26, 28]
WSET = [1, 2, 4, 5, 6]


def verify(packet):
    assert __debug__ and packet['key'] == [19, 30]
    sys.path.insert(0, str(P19 / 'Continuation' / 'F'))
    from H42DoubleTails import K, setup
    r, scope, hints, u = setup()
    assert scope == S[:-1] and u == U
    reg = PrimeRegistry(packet['ecpp'])
    seen = set()
    results = []
    expected = [[*S, 1, E, 2], [*S, 10], *[[*A, e] for e in [4, 6, 8, 10, 12]],
                *[[*D, e] for e in DSET if e != 6], [*S, 12], *[[*D, 6, W, e] for e in WSET]]
    assert [z['scope'] for z in packet['cases']] == expected
    stock = K.H.O.owner_registry()
    extra = K.H.registry((P19 / 'Continuation' / 'F' / 'H66FreePrimes.json',))
    assert extra(W)
    K.H.O.owner_registry = lambda: lambda p: stock(p) or extra(p)
    assert K.Z.exact_split({**K.seed(42), P: 10, 854308671269: 2, 40043070799: 2}, D[-1], DSET)['spectrum'] == DSET
    assert K.Z.exact_split({**K.seed(42), P: 10, 854308671269: 2, 40043070799: 2, D[-1]: 6}, W, WSET)['spectrum'] == WSET
    for z in packet['cases']:
        path = z['scope']
        if path[:len(S)] == S:
            w, base = r.copy(), scope
        else:
            assert path[:4] == [12, 42, P, 10]
            w, base = K.seed(42), [12, 42]
        for p, e in zip(path[len(base)::2], path[len(base)+1::2]):
            assert p not in w and K.H.O.owner_registry()(p) and e in K.H.F.E.split(w, p)
            w[p] = e
        rows = list(w.items())
        st = C.State(rows)
        f = z['forest']
        roots, edges, head = (f[k] for k in ('roots', 'owners', 'head'))
        assert 1 <= head <= 1024 and not st.conflict
        seen.update(q for q in [*roots, *(q for q, _ in edges)] if q >= 2**64)
        C.validate_forest(st, roots, edges, head, reg)
        a = C.Forest(st, roots, edges, head).lower()[0]
        b = exact_absence_bound(rows, roots, edges, head, st.bad, B)
        assert a == b and a > B and len(str(a))-1 == z['floor']
        results.append(dict(scope=path, floor=z['floor'], closed=True, roots=len(roots), edges=len(edges)))
    assert seen == set(map(int, packet['ecpp']))
    assert len({tuple(z['scope']) for z in results}) == 33
    return dict(leaves=results, square_subaxis={'scope': D[:-1], 'owner': D[-1], 'spectrum': DSET},
                square_subsubaxis={'scope': [*D, 6], 'owner': W, 'spectrum': WSET})


if __name__ == '__main__':
    print(json.dumps(verify(json.loads((HERE / 'H42Forest.json').read_bytes())), sort_keys=True))
