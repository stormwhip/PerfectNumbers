"""Check V23 arithmetic clauses and domain coverage; never import discovery."""
import argparse
from bisect import bisect_left
from functools import lru_cache
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Arithmetic import basic, floor, remove
sys.path.insert(0, str(HERE.parents[1] / 'ProofTreeV22'))
from BigPrime import PrimeRegistry, prime64

MAX_ROUGH = 100_000
MAX_NODES = 100_000
MAX_DEPTH = 64
MAX_DIGITS = 2400
MAX_BYTES = 24_000_000


def require(ok, why):
    if not ok:
        raise ValueError(why)


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), 'duplicate object key')
    return out


def load(path):
    require(path.stat().st_size <= MAX_BYTES, 'file exceeds cap')
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def integer(x, lo, hi):
    require(type(x) is int and lo <= x <= hi, 'invalid integer')
    return x


def schema(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), 'unexpected fields')


def powers(data, prime):
    require(isinstance(data, list) and len(data) <= MAX_DEPTH, 'invalid exact rows')
    rows = []
    for pair in data:
        require(isinstance(pair, list) and len(pair) == 2, 'invalid exact row')
        p, e = pair
        rows.append((prime(p), integer(e, 1, 6000)))
    require([p for p, _ in rows] == sorted({p for p, _ in rows}), 'unordered or repeated exact row')
    odd = [(p, e) for p, e in rows if e % 2]
    require(not odd or (len(odd) == 1 and all(a % 4 == 1 for a in odd[0])), 'illegal Euler hypothesis')
    return tuple(rows)


def subset(data, prime):
    require(isinstance(data, list) and len(data) <= 512, 'invalid prime list')
    items = [prime(p) for p in data]
    require(items == sorted(set(items)), 'unordered or repeated prime')
    return frozenset(items)


def scope(item, prime):
    schema(item, 'rows ban present')
    rows = powers(item['rows'], prime)
    ban = subset(item['ban'], prime)
    present = subset(item['present'], prime)
    require(not ({p for p, _ in rows} & present), 'redundant present assertion')
    return (rows, ban, present)


def authenticate(chains):
    registry = PrimeRegistry(chains)

    @lru_cache(maxsize=4096)
    def prime(p):
        require(type(p) is int and 3 <= p and p.bit_length() <= 8192 and p % 2, 'invalid prime')
        require(prime64(p) if p < 2**64 else registry(p), 'unproved prime')
        return p

    return prime


def domain(state, p, bound):
    """All potentially valid exact exponents, including the absent alternative."""
    rows, ban, present = state
    require(p not in ban and p not in {r for r, _ in rows}, 'split axis already assigned')
    why, x, d = basic(rows, ban, present, bound)
    if why:
        return []
    _, c = remove(d, p)
    m = x*d*prod(q for q in present if d % q)
    c = max(c, int(p in present))
    if m > bound:
        return []
    cap = bound // m
    out = [0] if c == 0 else []
    exponent, increment = c, 1
    vacant = not any(e % 2 for _, e in rows)
    while increment <= cap:
        if exponent and (not exponent % 2 or (vacant and p % 4 == exponent % 4 == 1)):
            out.append(exponent)
        exponent += 1
        increment *= p
    return out


def child(state, p, e):
    rows, ban, present = state
    if not e:
        return rows, ban | {p}, present
    i = bisect_left(rows, (p, e))
    return rows[:i] + ((p, e),) + rows[i:], ban, present - {p}


def implies(state, lemma):
    rows, ban, present = state
    exact, forbidden, required = lemma
    return (forbidden <= ban and set(exact) <= set(rows)
            and required <= (present | {p for p, _ in rows}))


def identity(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode('ascii')).hexdigest()


def check(queries, proof):
    schema(queries, 'digits registry scopes')
    schema(proof, 'schema query_sha256 rough lemmas trees')
    require(proof['schema'] == 'V23FIN1' and proof['query_sha256'] == identity(queries), 'seed binding mismatch')
    bound = 10**integer(queries['digits'], 1, MAX_DIGITS)
    prime = authenticate(queries['registry'])
    rough = integer(proof['rough'], 2, MAX_ROUGH)
    require(isinstance(queries['scopes'], dict) and len(queries['scopes']) <= MAX_NODES, 'invalid scopes')
    require(isinstance(proof['trees'], dict) and proof['trees'].keys() == queries['scopes'].keys(), 'missing or extra scoped tree')
    require(isinstance(proof['lemmas'], list) and len(proof['lemmas']) <= MAX_NODES, 'invalid lemma count')
    lemmas = []
    for item in proof['lemmas']:
        lemma = scope(item, prime)
        require(floor(*lemma, bound, rough)[0] is not None, 'unproved local conflict lemma')
        lemmas.append(lemma)
    nodes = 0
    hits = [0] * len(lemmas)

    def tree(state, node, depth):
        nonlocal nodes
        nodes += 1
        require(depth <= MAX_DEPTH and nodes <= MAX_NODES, 'proof exceeds traversal cap')
        require(isinstance(node, list), 'malformed node')
        if node == ['open']:
            return False
        if len(node) == 2 and node[0] == 'use':
            i = integer(node[1], 0, len(lemmas)-1)
            require(implies(state, lemmas[i]), 'learned lemma is not implied by current scope')
            hits[i] += 1
            return True
        require(len(node) == 3 and node[0] == 'split' and isinstance(node[2], list), 'malformed split')
        p = prime(node[1])
        es = domain(state, p, bound)
        require(len(es) == len(node[2]), 'incomplete exponent coverage')
        closed = True
        for e, edge in zip(es, node[2]):
            require(isinstance(edge, list) and len(edge) == 2 and type(edge[0]) is int and edge[0] == e, 'wrong exponent')
            if not tree(child(state, p, e), edge[1], depth+1):
                closed = False
        return closed

    results = {k: 'PROVED' if tree(scope(v, prime), proof['trees'][k], 0) else 'OPEN'
               for k, v in queries['scopes'].items()}
    return {'results': results, 'proof_nodes': nodes, 'lemma_count': len(lemmas),
            'lemma_reuses': sum(max(0, h-1) for h in hits)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queries', type=Path)
    parser.add_argument('proof', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(check(load(args.queries), load(args.proof)), indent=2))
    except (ArithmeticError, ValueError, RecursionError, OSError) as exc:
        sys.exit(f'INVALID: {exc}')
