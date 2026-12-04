"""Cold-bind a single h38 factor-pilot receipt to its full stock ancestry."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from H38Breadth import B, rebuild
from Verify import MAX_DEPTH, _arithmetic, _seed, _vp, verify_summary

PARENT = '3ef2bb09e8cfdbc8151dbaa1648f7b04a6ff3d739535741ca2870feae5be81aa'
ROW, DEPTH, BASE = 45657, 3, 1922507159


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--b-dir', type=Path, default=B)
    a = p.parse_args()
    if not __debug__:
        p.error('assertions must be enabled')
    seed, parent, reg, before, old, (_, seed_text, splice) = rebuild(a.b_dir)
    assert before['after'] == [27800, 25]
    inherited = json.loads((HERE / 'H38Last25.json').read_bytes())
    from BigPrime import PrimeRegistry
    add = PrimeRegistry(inherited['ecpp'])
    prime = lambda q: reg(q) or add(q)
    old_map = {s['row']:s for s in old}
    grafts = {}
    for x in inherited['rows']:
        i = x['row']
        leaf = old_map[i]
        assert i not in grafts and leaf['depth'] == x['depth']
        assert sha256(leaf['seed'].encode('ascii')).hexdigest() == x['seed_sha256']
        # A fresh full-tree replay below validates all these inherited grafts.
        grafts[i] = x['proofs']
    tree = splice(parent, parent.splitlines(), grafts)
    assert sha256(tree.encode('ascii')).hexdigest() == PARENT
    rows = []

    def collect(i, depth, state):
        rows.append(dict(row=i,depth=depth,seed=seed_text(2400,state)))

    cold = verify_summary(seed,tree,registry=prime,collect_open=False,open_selector=collect)
    assert (cold.closed_leaves,cold.open_leaves) == (27895,22)
    frozen = json.loads(gzip.decompress((HERE / 'H38Open22.json.gz').read_bytes()))
    assert frozen['graft_sha256'] == PARENT and rows == frozen['frontier']
    leaf, = (x for x in rows if x['row'] == ROW)
    data = json.loads((HERE / 'H38Leaf45657.json').read_bytes())
    assert leaf['depth'] == data['depth'] == DEPTH and data['row'] == ROW
    assert leaf['seed'] == data['seed'] and sha256(leaf['seed'].encode('ascii')).hexdigest() == data['leaf_sha256']
    _, state = _seed(leaf['seed'],prime)
    assert dict(state.exact)[BASE] == 28 and not state.euler
    Z = (BASE**29-1)//(BASE-1)
    assert len(str(Z)) == data['cyclo_digits'] == 260
    D = _arithmetic(state).d
    for q in data['cached_factors']:
        assert prime(q) and Z % q == D % q == 0
        _, Z = _vp(Z,q)
    residual = Z
    # All displayed producer divisors must divide the same post-cache input.
    # Later stages may use a quotient of it; an exit code is not proof.
    for attempt in data['attempts']:
        for d in attempt['divisors']:
            assert 1 < d < Z and Z % d == 0
    new = data['certified_new']
    assert new == [23412629,3856495343] and new[0]*new[1] == 90290694705886747
    observed = {d for attempt in data['attempts'] for d in attempt['divisors']}
    for q in new:
        assert q in observed and prime(q) and residual%q == D%q == 0
        c, residual = _vp(residual,q)
        assert c == 1
    assert len(str(residual)) == data['unresolved_digits'] == 239
    assert data['proof'] is None
    print(json.dumps(dict(status='OPEN',row=ROW,depth=DEPTH,parent_sha256=PARENT,
                          leaf_sha256=data['leaf_sha256'],open_leaves=cold.open_leaves,
                          cached_labels=data['cached_factors'],certified_new=new,
                          residual_digits=len(str(residual))),sort_keys=True))


if __name__ == '__main__':
    main()
