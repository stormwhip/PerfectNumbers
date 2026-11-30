"""Single genuine (7,12) donor-tree transplant onto the 59 remaining exact parents/cells.

Donor trees: Seven-12-2-*.json.gz (f=12), Tail7-{2,6,10}.json.gz (f=42), Growth-712-* extras.
The Compose kernel re-derives every valuation, so a donor only supplies owner hints.
"""
import sys, json, gzip, time
from pathlib import Path
from math import prod

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *


def donor_trees():
    trees = {}
    for pth in sorted(UE.glob('Seven-12-*.json.gz')):
        d = json.loads(gzip.decompress(pth.read_bytes()))
        trees[pth.stem.replace('.json', '')] = dict(roots=d['roots'], edges=[tuple(e) for e in d['edges']],
                                                   head=d.get('head', 192))
    for pth in sorted(UE.glob('Tail7-*.json.gz')):
        d = json.loads(gzip.decompress(pth.read_bytes()))
        trees[pth.stem.replace('.json', '')] = dict(roots=d['roots'], edges=[tuple(e) for e in d['edges']],
                                                   head=d.get('head', 192))
    for pth in sorted(CE.glob('Growth-712-*.json')):
        d = json.loads(pth.read_bytes())
        if d.get('extra'):
            trees[pth.stem] = dict(roots=[], edges=[tuple(e) for e in d['extra']], head=d.get('head', 128))
    return trees


def reforest(pk, bad, donor, head=None, verbose=False):
    """BFS re-root of one donor tree at all certified primes dividing the exact state's D."""
    s = state(pk, bad)
    assert not s.conflict
    fixed = set(s.rows) | set(s.bad)
    free = set()
    adj = {}
    for q, z in donor['edges']:
        free.add(q); free.add(z)
        adj.setdefault(z, []).append(q)
    # roots: donor nodes (or any prime) dividing D
    roots = sorted(p for p in free if p not in fixed and s.D % p == 0)
    seen = set(roots)
    edges = []
    queue = list(roots)
    while queue:
        z = queue.pop()
        for q in adj.get(z, ()):
            if q in seen or q in fixed:
                continue
            if s.D % q == 0:
                continue
            seen.add(q)
            edges.append((q, z))
            queue.append(q)
    ck = prime_checker()
    if not roots:
        return None
    C.validate_forest(s, roots, edges, head or donor['head'], ck)
    lb = C.Forest(s, roots, edges, head or donor['head']).lower()[0]
    if verbose:
        print('   ', donor.get('name'), len(roots), len(edges), len(str(lb)) - 1)
    return lb, dict(roots=len(roots), edges=len(edges), head=head or donor['head'])


def main_rows():
    rows = space()
    rem = residual()
    trees = donor_trees()
    ck = prime_checker()
    print('donors', len(trees), flush=True)
    res = {}
    for tag in sorted(rem):
        pk = rows[tag]
        s = state(pk)
        res[tag] = []
        for name, tr in trees.items():
            t0 = time.time()
            try:
                got = reforest(pk, (), tr)
            except AssertionError:
                got = None
            if got is None:
                continue
            lb, info = got
            res[tag].append((len(str(lb)) - 1, name, info['roots'], info['edges']))
        best = max(res[tag]) if res[tag] else None
        print(f'{tag:12s} best_digits={best[0] if best else None} donor={best[1] if best else None} '
              f'roots/edges={best[2:] if best else None} base_digits~{len(str(s.base))-1}', flush=True)
    return res


if __name__ == '__main__':
    assert __debug__
    main_rows()
