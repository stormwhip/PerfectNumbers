"""Verify an OPEN refinement of the exact (19,30):f2:h8 cell. No search data."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT1930 = HERE.parent
sys.path.insert(0, str(ROOT1930.parents[1] / 'ProofTreeV22'))
from BigPrime import load_registry
from Verify import verify_summary

SCOPE = (
    (19, 30),
    (243270318891483838103593381595151809701, 2),
    (1517447385988826624856071573502814124388188817307601190223067900871037679977, 8),
)
DIGEST = 'eaf4bca1686a987464febb61e6f16eab2d50be408a82396ecd507fd281ed2d23'


def replay():
    if not __debug__:
        raise ValueError('run the V22 checker with assertions enabled')
    tree = gzip.decompress((HERE / 'Partial.tree.gz').read_bytes())
    if sha256(tree).hexdigest() != DIGEST:
        raise ValueError('partial tree digest mismatch')
    seed = 'V22SEED1\nbound 2400\n' + ''.join(f'exact {p} {e}\n' for p, e in SCOPE)
    registry = load_registry(ROOT1930 / 'Registry.json')
    levels, states = {}, set()

    def observe(line, depth, state):
        levels[line] = depth
        states.add((state.exact, state.present, state.ban))

    proof = verify_summary(seed, tree.decode('ascii'), registry=registry, collect_open=False,
                           open_selector=observe)
    if (proof.proved, proof.closed_leaves, proof.open_leaves, len(levels), len(states)) != (False, 32200, 108, 108, 108):
        raise ValueError('incorrect exact partial coverage')
    return {'status': 'OPEN', 'closed_leaves': proof.closed_leaves, 'open_leaves': proof.open_leaves,
            'unique_exact_open_states': len(states), 'open_at_depth_250': [l for l, d in levels.items() if d == 250],
            'tree_sha256': DIGEST}


if __name__ == '__main__':
    print(json.dumps(replay(), sort_keys=True))
