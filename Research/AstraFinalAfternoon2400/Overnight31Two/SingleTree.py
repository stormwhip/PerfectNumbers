"""Discovery-only: reuse whole harvested sigma trees whose node set covers a target's roots.

A preserved tree already contains only sigma-consistent edges (q divides a sigma of
its parent at a candidate exponent), so its induced subforest rooted at the target's
compulsory primes can be evaluated directly with the frozen DP for the target row.
"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402


def load_trees():
    return json.loads((HERE / 'forest_harvest.json').read_text())


def subforest(tree, roots):
    """Induced subtree edges for the given roots inside a preserved tree graph."""
    kids = defaultdict(list)
    root_set = set(tree['roots'])
    for q, z in tree['owners']:
        kids[z].append(q)
    edges = []
    stack = list(roots)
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
    return edges, ok


def evaluate(state, roots, edges, head):
    F = C.Forest(state, roots, edges, head, record=True)
    b, w = F.lower()
    return b, w


def main():
    h = int(sys.argv[1])
    roots = [int(x) for x in sys.argv[2].split(',')]
    maxeval = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    t0 = time.time()
    state = C.State([(31, 2), (331, h)])
    roots = [z for z in roots if state.D % z == 0]
    print('h', h, 'roots', roots, 'X*D digits', len(str(state.X * state.D)), flush=True)
    trees = load_trees()
    print('trees', len(trees), 'load', round(time.time() - t0, 1), flush=True)
    cands = []
    for t in trees:
        nodes = set(t['roots'])
        owners = [tuple(e) for e in t['owners']]
        nodes.update(q for q, _ in owners)
        if not set(roots) <= nodes:
            continue
        edges, ok = subforest(t, roots)
        if not ok:
            continue
        cands.append((len(edges), t['head'], tuple(edges)))
    cands.sort(reverse=True)
    print('covering trees', len(cands), 'time', round(time.time() - t0, 1), flush=True)
    best = (0, None)
    tried = 0
    for nedge, head, edges in cands[:maxeval]:
        head = min(max(head, 1), 1024)
        for hh in sorted({head, min(1024, head * 2)}):
            b, w = evaluate(state, roots, list(edges), hh)
            tried += 1
            if b > best[0]:
                best = (b, (hh, edges))
                print('  digits', len(str(b)) - 1, 'head', hh, 'edges', nedge,
                      't', round(time.time() - t0, 1), flush=True)
            if b > B:
                break
        if best[0] > B:
            break
    b, (head, edges) = best
    out = {'h': h, 'roots': roots, 'head': head,
           'owners': sorted([q, z] for q, z in edges), 'digits': len(str(b)) - 1}
    (HERE / f'tree_h{h}.json').write_text(json.dumps(out))
    print(json.dumps({'h': h, 'digits': len(str(b)) - 1, 'closed': b > B, 'tried': tried}))


if __name__ == '__main__':
    main()
