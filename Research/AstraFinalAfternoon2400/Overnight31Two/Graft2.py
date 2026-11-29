"""Discovery-only: union-graph BFS grafting of harvested sigma-chain trees onto a row.

Valid lower-bound structure for any forest (the DP is evaluated by the sealed
verifier); the search here only picks which known divisibility edges to keep.
"""
import json
import sys
from collections import defaultdict, deque
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402


def load_union():
    trees = json.loads((HERE / 'forest_harvest.json').read_text())
    kids = defaultdict(set)
    heads = defaultdict(int)
    for t in trees:
        for q, z in t['owners']:
            kids[z].add(q)
            heads[z] = max(heads[z], t['head'])
    return kids, heads


KIDS, HEADS = load_union()


def build_forest(state, roots, budget=3000, depth=12, prefer_big=True):
    """BFS over the union graph from the roots, assigning one parent per node."""
    banned = set(BANNED) | set(dict(state.rows))
    present = set(state.present)
    have = set(roots)
    owners = {}
    q = deque((z, 0) for z in roots)
    order = []
    while q and len(owners) < budget:
        z, d = q.popleft()
        kids = KIDS.get(z, ())
        kids = sorted(kids, key=lambda x: -x if prefer_big else x)
        for child in kids:
            if child in have or child in banned or child in state.rows or child in present:
                continue
            if state.D % child == 0:
                continue
            have.add(child)
            owners[child] = z
            order.append((child, z))
            if d + 1 < depth:
                q.append((child, d + 1))
            if len(owners) >= budget:
                break
    return owners


def evaluate(state, roots, owners, head):
    F = C.Forest(state, roots, list(owners.items()), head, record=True)
    b, w = F.lower()
    return b, w, F


def main():
    heads = [int(x) for x in sys.argv[1:]] or [160]
    targets = {4: [3, 5, 37861, 63601],
               6: [3, 2180921, 604842197],
               130: [3, 263, 5503, 77291],
               172: [3, 9343, 25951],
               178: [3, 359],
               282: [3]}
    for h, roots in targets.items():
        state = C.State([(31, 2), (331, h)])
        roots = [z for z in roots if state.D % z == 0]
        for budget in (500, 1500, 4000):
            for depth in (6, 12):
                owners = build_forest(state, roots, budget=budget, depth=depth)
                best = (0, None)
                for head in heads:
                    b, w, F = evaluate(state, roots, owners, head)
                    if b > best[0]:
                        best = (b, head, w, F)
                b, head, w, F = best
                print(json.dumps({'h': h, 'budget': budget, 'depth': depth,
                                  'nodes': len(owners), 'head': head,
                                  'digits': len(str(b)) - 1, 'closed': b > B}), flush=True)


if __name__ == '__main__':
    main()
