"""Discovery-only local search: graft harvested sigma-chain subtrees onto a target row.

Validity is independent of this search: any forest graph is re-evaluated by the
sealed replay, and the search only decides which known sigma-divisibility edges
to include.  The DP is not monotone in the edge set (global stripping pool), so
this is a genuine local search with full re-evaluation.
"""
import json
import sys
import time
from collections import defaultdict
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402


def subtree_of(t):
    kids = defaultdict(list)
    for q, z in t['owners']:
        kids[z].append(q)
    out = {}
    for node in list(t['roots']) + list(kids):
        edges = []
        stack = [node]
        ok = True
        seen = set()
        while stack:
            z = stack.pop()
            if z in seen:
                ok = False
                break
            seen.add(z)
            for q in kids.get(z, ()):
                edges.append((q, z))
                stack.append(q)
        if ok:
            out[node] = (tuple(edges), t['head'])
    return out


def load_options():
    trees = json.loads((HERE / 'forest_harvest.json').read_text())
    opts = defaultdict(list)
    for t in trees:
        sub = subtree_of(t)
        for node, (edges, head) in sub.items():
            opts[node].append((edges, head))
    return opts


OPTS = None


def state_for(h):
    return C.State([(31, 2), (331, h)])


class Forest:
    def __init__(self, state, roots):
        self.s = state
        self.roots = tuple(sorted(roots))
        self.parent = {}
        self.head = 128

    def add_subtree(self, z, edges, replace=False):
        """Attach a harvested subtree rooted at z.  Returns nodes actually added."""
        if replace:
            # drop current descendants of z
            kids = defaultdict(list)
            for q, p in self.parent.items():
                kids[p].append(q)
            stack = list(kids.get(z, ()))
            drop = set()
            while stack:
                q = stack.pop()
                drop.add(q)
                stack.extend(kids.get(q, ()))
            for q in drop:
                self.parent.pop(q, None)
        have = set(self.roots) | set(self.parent)
        added = []
        queue = [(q, p) for (q, p) in edges if p == z]
        while queue:
            q, p = queue.pop()
            if q in have or q in self.s.rows or q in self.s.bad or q in self.s.present:
                continue
            if self.s.D % q == 0:
                continue
            self.parent[q] = p
            have.add(q)
            added.append(q)
            for (qq, pp) in edges:
                if pp == q:
                    queue.append((qq, q))
        return added

    def evaluate(self):
        F = C.Forest(self.s, self.roots, list(self.parent.items()), self.head, record=True)
        b, w = F.lower()
        return b, w, F

    def prune_unused(self):
        """Keep only nodes reachable from roots."""
        kids = defaultdict(list)
        for q, p in self.parent.items():
            kids[p].append(q)
        keep = set()
        stack = list(self.roots)
        while stack:
            z = stack.pop()
            if z in keep:
                continue
            keep.add(z)
            stack.extend(kids.get(z, ()))
        for q in list(self.parent):
            if q not in keep:
                self.parent.pop(q)


def best_standalone(state, opts, root, v, head_cap=1024, topk=40):
    cands = []
    for edges, head in opts.get(root, ()):
        head = min(head, head_cap)
        F = C.Forest(state, [root], list(edges), head, record=True)
        val = F.node(root, v, 0)
        cands.append((val, head, edges))
    cands.sort(reverse=True)
    return cands[:topk]


def main():
    global OPTS
    h = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    roots = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [3, 5, 37861, 63601]
    t0 = time.time()
    OPTS = load_options()
    state = state_for(h)
    roots = [z for z in roots if state.D % z == 0]
    print('roots', roots, 'X*D digits', len(str(state.X * state.D)), flush=True)
    forest = Forest(state, roots)
    # initial: best standalone subtree per root
    for root in roots:
        v = valuation(state.D, root)
        cands = best_standalone(state, OPTS, root, v)
        if cands:
            forest.add_subtree(root, cands[0][2], replace=True)
            forest.head = max(forest.head, cands[0][1])
    b, w, F = forest.evaluate()
    print('initial digits', len(str(b)) - 1, 'nodes', len(forest.parent), 'head', forest.head, flush=True)
    best = b
    it = 0
    stall = 0
    while b <= B and it < 400 and time.time() - t0 < 1200:
        it += 1
        b, w, F = forest.evaluate()
        if b > best:
            best = b
            stall = 0
        else:
            stall += 1
        if b > B:
            break
        if w is None:
            break
        path = list(F.witness(w))
        improved = False
        for (z, f, Cc) in path:
            if z in state.rows or z in state.bad:
                continue
            v = valuation(state.D, z) if z in roots else None
            # try to add/replace children of z from harvested trees
            cands = []
            for edges, head in OPTS.get(z, ()):
                cands.append((edges, head))
            # rank by total size then try best few
            cands.sort(key=lambda e: -len(e[0]))
            for edges, head in cands[:8]:
                old = dict(forest.parent)
                oldhead = forest.head
                forest.add_subtree(z, edges, replace=True)
                forest.head = max(forest.head, head)
                b2, w2, F2 = forest.evaluate()
                if b2 > b:
                    b = b2
                    improved = True
                    break
                forest.parent = old
                forest.head = oldhead
            if improved:
                break
            # or: try raising head
            for head in (256, 512, 1024):
                if head <= forest.head:
                    continue
                oldhead = forest.head
                forest.head = head
                b2, w2, F2 = forest.evaluate()
                if b2 > b:
                    b = b2
                    improved = True
                    break
                forest.head = oldhead
            if improved:
                break
        if not improved:
            if stall > 3:
                break
        print('iter', it, 'digits', len(str(b)) - 1, 'nodes', len(forest.parent),
              'head', forest.head, 't', round(time.time() - t0, 1), flush=True)
    print(json.dumps({'h': h, 'digits': len(str(b)) - 1, 'closed': b > B,
                      'nodes': len(forest.parent), 'head': forest.head}))
    json.dump({'h': h, 'roots': roots, 'head': forest.head,
               'owners': sorted([q, z] for q, z in forest.parent.items())},
              (HERE / f'forest_h{h}.json').open('w'))


if __name__ == '__main__':
    main()
