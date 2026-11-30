"""Aggressive witness-shell pruning of a (11,48) cell forest, validated by the frozen
Compose.Forest recurrence.  Emits a small cert forest whose bound still exceeds B."""
import sys, json
from pathlib import Path
from math import gcd, prod
H = Path(__file__).resolve().parent
B_DIR = H.parents[1] / 'DualKeyBreakthrough2400/B'
sys.path.insert(0, str(B_DIR))
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from Heads1148 import C, T, B, K
from FastForest import FastForest


def shell_prune(rows, roots, owners, head, ecpp, max_shell=12, verbose=False):
    s = C.State(rows)
    ff = FastForest(s, roots, owners, head, record=True)
    v, mark = ff.lower()
    wit = list(ff.witness(mark))
    parent = {q: z for q, z in owners}
    keep_nodes = {z for z, f, c in wit}
    # add parent chain of witness nodes
    for z in list(keep_nodes):
        cur = z
        while cur in parent:
            cur = parent[cur]
            keep_nodes.add(cur)
    kids = {}
    for q, z in owners:
        kids.setdefault(z, []).append(q)
    allnodes = set(roots) | {q for q, z in owners} | {z for q, z in owners}
    best = None
    for shell in range(max_shell + 1):
        edges = [(q, z) for q, z in owners if q in keep_nodes and z in keep_nodes]
        # keep only edges reachable from roots within keep_nodes
        kk = {}
        for q, z in edges:
            kk.setdefault(z, []).append(q)
        seen = set(roots)
        stack = list(roots)
        while stack:
            z = stack.pop()
            for q in kk.get(z, ()):
                if q not in seen:
                    seen.add(q)
                    stack.append(q)
        edges = [(q, z) for q, z in edges if q in seen and z in seen]
        f = C.Forest(s, roots, edges, head)
        vv = f.lower()[0]
        if verbose:
            print(' shell', shell, 'nodes', len(seen), 'edges', len(edges), 'floor', len(str(vv)) - 1, flush=True)
        if vv > B:
            best = (vv, edges, seen)
            break
        # expand one shell: all children of kept nodes (from full owners)
        add = set()
        for z in seen:
            for q in kids.get(z, ()):
                add.add(q)
        if not add - seen:
            break
        keep_nodes |= add
    return best, len(parent), v


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    import Verify11 as V
    cert = json.loads((H / 'certs' / sys.argv[1]).read_bytes() if len(sys.argv) > 1 else b'{}')
    raise SystemExit('use prune_lib from harness')
