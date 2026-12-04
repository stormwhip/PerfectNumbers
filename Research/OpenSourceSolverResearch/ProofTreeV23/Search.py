"""Resource-bounded finite-domain search with reusable arithmetic nogoods."""
import argparse
import json
from functools import lru_cache
from pathlib import Path
import sys
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Check import (MAX_DEPTH, MAX_NODES, MAX_ROUGH, authenticate, child, domain,
                   identity, implies, load, scope)
from Arithmetic import floor, primes_to, remove


def serialize(s):
    rows, ban, present = s
    return {'rows': [list(pair) for pair in rows], 'ban': sorted(ban), 'present': sorted(present)}


def discover(queries, rough=1000, depth=4, limit=3000, learn=False, minimize=False):
    bound = 10**queries['digits']
    prime = authenticate(queries['registry'])
    lemmas, lookup = [], {}
    trees, priorities = {}, {}
    metrics = dict(nodes=0, arithmetic_calls=0, reuses=0, axes=0)
    remaining = 0

    @lru_cache(maxsize=4096)
    def arithmetic(state):
        metrics['arithmetic_calls'] += 1
        return floor(*state, bound, rough)

    def close(state):
        rows, ban, present = state
        if learn and minimize:
            # Each deletion is checked using only the retained assumptions.
            for p in sorted(ban):
                proposal = (rows, ban - {p}, present)
                if arithmetic(proposal)[0]:
                    ban = proposal[1]
            for p in sorted(present):
                proposal = (rows, ban, present - {p})
                if arithmetic(proposal)[0]:
                    present = proposal[2]
            for row in rows:
                proposal = (tuple(t for t in rows if t != row), ban, present)
                if arithmetic(proposal)[0]:
                    rows = proposal[0]
        if len(rows) > MAX_DEPTH or len(ban) > 512:
            return ['open']
        lemma = (rows, ban, present)
        if learn and lemma in lookup:
            return ['use', lookup[lemma]]
        i = len(lemmas)
        lookup[lemma] = i
        lemmas.append(serialize(lemma))
        return ['use', i]

    def visit(state, n, parent_axis=0):
        nonlocal remaining
        metrics['nodes'] += 1
        remaining -= 1
        if learn:
            for i, lemma in lookup.items():
                if implies(state, i):
                    metrics['reuses'] += 1
                    return ['use', lemma]
        reason, _, d = arithmetic(state)
        if reason:
            return close(state)
        if n == depth or remaining < 2:
            return ['open']
        _, _, present = state
        candidates = set(present)
        for p in trial:
            if d % p == 0:
                candidates.add(p)
                d = remove(d, p)[0]
                if d == 1:
                    break
        if 1 < d < 2**64:
            from Check import prime64
            if prime64(d):
                candidates.add(d)
        from math import gcd
        candidates.update(p for p in priorities if gcd(d, p) == p)
        candidates -= {p for p, _ in state[0]} | state[1]
        options = []
        for p in sorted(candidates):
            es = domain(state, p, bound)
            if len(es) <= remaining and len(es) <= 256:
                options.append((len(es), 0 if p == parent_axis else 1, -p, es))
        if not options:
            return ['open']
        _, _, q, es = min(options)
        p = -q
        metrics['axes'] += 1
        edges = []
        # Reserve one node for every later sibling; budget exhaustion leaves
        # explicit OPEN nodes rather than silently dropping children.
        remaining -= len(es)
        for e in es:
            remaining += 1
            edges.append([e, visit(child(state, p, e), n+1, p)])
        return ['split', p, edges]

    trial = tuple(p for p in primes_to(max(rough, 2000)) if p != 2)
    for v in queries['scopes'].values():
        for p, _ in v['rows']:
            priorities[prime(p)] = True
    for k, v in queries['scopes'].items():
        remaining = min(limit, MAX_NODES - metrics['nodes'])
        if remaining < 1:
            raise ValueError('batch exhausted verifier node cap')
        trees[k] = visit(scope(v, prime), 0)
    return {'schema': 'V23FIN1', 'query_sha256': identity(queries), 'rough': rough,
            'lemmas': lemmas, 'trees': trees}, metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queries', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rough', type=int, default=1000)
    parser.add_argument('--depth', type=int, default=4)
    parser.add_argument('--nodes', type=int, default=3000, help='per-scope cap')
    parser.add_argument('--learn', action='store_true', help='reuse compatible arithmetic clauses within the batch')
    parser.add_argument('--minimize', action='store_true', help='enable learning and try removing premises from clauses')
    args = parser.parse_args()
    if not (2 <= args.rough <= MAX_ROUGH and 0 <= args.depth <= MAX_DEPTH and 1 <= args.nodes <= MAX_NODES):
        parser.error('resource limit outside verifier range')
    start = process_time()
    proof, metrics = discover(load(args.queries), args.rough, args.depth, args.nodes, args.learn or args.minimize, args.minimize)
    args.output.write_text(json.dumps(proof, separators=(',', ':'))+'\n', encoding='ascii')
    print(json.dumps(dict(metrics, cpu_seconds=process_time()-start)))
