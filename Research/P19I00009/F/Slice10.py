"""Cold hybrid proof of anchor16/pivot16/v137=10; --d6 verifies F's branch alone."""
import argparse
from functools import cache
import gzip
import hashlib
import json
from math import gcd, prod
from pathlib import Path
import runpy
import sys

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
from Check import A, BASE, P, R19, S, T, anchor_packet, sig, vp

J = 2346320474383711003267
L = 5753418748049134890191519193579519188845793892328189745893412745111069861751314484518717299703845551638145758191911171590851273
PARENT = {19: 30, T: 2, S: 6, A: 16, P: 16, 137: 10}


def parts():
    loader = runpy.run_path(str(R19 / 'Paired/Leaves.py'))
    V = loader['M']['Verify']
    base = loader['registry']()
    sys.path.insert(0, str(R19 / 'Paired'))
    import BanCost
    import ExactState
    from BigPrime import PrimeRegistry
    bundle = json.loads((H / 'D6Registry.json').read_bytes())
    assert bundle['schema'] == 'V22ECPP1' and set(bundle['ecpp']) == {str(J), str(L)}
    own = PrimeRegistry(bundle['ecpp'])

    @cache
    def verified(p):
        return base(p) or str(p) in bundle['ecpp'] and own(p)

    assert all(verified(p) for p in (*PARENT, J, L, 29))
    return V, BanCost, ExactState, PrimeRegistry, verified


def d6(K, E, parent):
    rows = parent | {J: 6}
    X, out, D = E.state(rows)
    assert J not in PARENT and sig(137, 10) % J == 0
    assert sig(J, 6) == 29*L and vp(D, L) == 1
    # Possible large valuations can be eliminated without evaluating their outputs.
    assert X*D*L**2 > BASE and X*D*L <= BASE
    size = {}
    for e in (1, 2):
        child = rows | {L: e}
        x = prod(q**h for q, h in child.items())
        z = out*sig(L, e)
        odd = z//(z & -z)
        size[e] = x*(odd//gcd(x, odd))
    assert size[2] > BASE and size[1] <= BASE and E.split(rows, L) == [1]
    fixed = rows | {L: 1}
    assert L % 4 == 1 and sum(e % 2 for e in fixed.values()) == 1
    a, b, _ = K.cost(fixed, (S, A, P))
    assert a == b and a > BASE
    sys.path.insert(0, str(R19.parent / 'PairedAudit'))
    import Many
    independent = Many.check(16, P, parent[P], (S, A, P), override=fixed)
    floor = lambda x: len(str(int(x))) - 1
    return {'vJ': 6, 'vL_domain_after_cheap_exclusions': [1],
            'vL2_size_floor10': floor(size[2]),
            'fixed_Euler_floor10': floor(a), 'independent_floor10': independent}


def verify(d6_only, pivot_height):
    assert __debug__ and pivot_height in (16, 18)
    anchor_packet(10, pivot_height)
    parent = PARENT | {P: pivot_height}
    V, K, E, PrimeRegistry, verified = parts()
    old = E.O.owner_registry
    E.O.owner_registry = lambda: verified
    try:
        assert E.split(parent, J) == [2, 4, 6, 8, 10]
        result = d6(K, E, parent)
    finally:
        E.O.owner_registry = old
    if d6_only:
        return {'scope': 'v137=10 and vJ=6 only', 'analytic': result}
    bundle = json.loads(gzip.decompress((H.parent / 'A/I10Stock.json.gz').read_bytes()))
    expected = {'2', '4', '8', '10'}
    assert set(bundle['rows']) == {f'KGe16x{height}I10D{x}' for height in (16, 18) for x in expected}
    branches = {x: bundle['rows'][f'KGe16x{pivot_height}I10D{x}'] for x in sorted(expected, key=int)}
    @cache
    def registry(p):
        if verified(p):
            return True
        k = str(p)
        if k in bundle['ecpp'] and PrimeRegistry({k: bundle['ecpp'][k]})(p):
            return True
        return False

    assert K.L.run()['whole_h6_forbids'] == 5
    receipts = {}
    for x, tree in branches.items():
        rows = parent | {J: int(x)}
        seed = 'V22SEED1\nbound 2400\n' + ''.join(f'exact {r} {e}\n' for r, e in rows.items())
        # Stock proof enters with only inherited ban 5; internal ban-abund
        # nodes may introduce further bans, so do not predeclare 7 here.
        seed += 'ban 5\n'
        proof = V.verify_summary(seed, tree, registry=registry, depth_limit=252, collect_open=False)
        assert proof.proved and not proof.open_leaves
        receipts[x] = {'closed': proof.closed_leaves, 'sha256': hashlib.sha256(tree.encode()).hexdigest()}
    return {'scope': [2, 6, 16, pivot_height, 10], 'proven_children': 1,
            'vJ_domain': [2, 4, 6, 8, 10], 'stock': receipts, 'analytic': result}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--d6', action='store_true')
    parser.add_argument('--pivot-height', type=int, choices=(16, 18), default=16)
    args = parser.parse_args()
    print(json.dumps(verify(args.d6, args.pivot_height), indent=2))
