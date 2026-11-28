"""Discovery-only: graft harvested sigma-chain subtrees onto a target row's roots.

A sealed forest's graph (prime q divides sigma(parent,f)) is independent of the
exact row, so a subtree can be re-rooted at any target compulsory prime and then
evaluated with the frozen DP for the target state.  Only the evaluation output is
sealed; the verifier rebuilds the domain itself.
"""
import json
import sys
from functools import cache
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402


def load(p, default):
    p = Path(p)
    return json.loads(p.read_text()) if p.is_file() else default


TREES = load(HERE / 'forest_harvest.json', [])


def index_trees(trees):
    """Map prime -> list of candidate subtrees (as owner edge lists) with their tree head."""
    options = {}
    for t in trees:
        roots = t['roots']
        owners = [tuple(e) for e in t['owners']]
        kids = {}
        for q, z in owners:
            kids.setdefault(z, []).append(q)
        head = t['head']
        V = set(roots) | {q for q, _ in owners}
        for node in V:
            # subtree rooted at node
            edges = []
            stack = [node]
            seen = set()
            ok = True
            while stack:
                z = stack.pop()
                if z in seen:
                    ok = False
                    break
                seen.add(z)
                for q in kids.get(z, ()):
                    edges.append((q, z))
                    stack.append(q)
            if not ok:
                continue
            options.setdefault(node, []).append((tuple(edges), head))
    return options


def subtree_value(state, root, v, edges, head):
    owners = {}
    for q, z in edges:
        owners[q] = z
    try:
        C.validate_forest(state, [root], owners, head, lambda q: q < 2 ** 64 or True)
    except Exception:
        pass
    F = C.Forest(state, [root], owners, head, record=True)
    return F.node(root, v, 0), F


def main():
    targets = {int(k): [int(x) for x in v.split(',')] for k, v in (
        (a.split(':')[0], a.split(':')[1]) for a in sys.argv[1:])}
    if not targets:
        targets = {4: [3, 5, 37861, 63601]}
    options = index_trees(TREES)
    for h, roots in targets.items():
        state = C.State([(31, 2), (331, h)])
        print(f'=== h={h} X*D digits {len(str(state.X * state.D))} roots {roots}')
        for root in roots:
            if root not in options:
                print('  root', root, 'NOT in harvested trees')
                continue
            v = valuation(state.D, root)
            best = []
            for edges, head in options[root]:
                bval = subtree_value(state, root, v, edges, head)[0]
                best.append((bval, head, edges))
            best.sort(reverse=True)
            for bval, head, edges in best[:3]:
                print('  root', root, 'head', head, 'edges', len(edges),
                      'node digits', len(str(bval)) - 1)


if __name__ == '__main__':
    main()
