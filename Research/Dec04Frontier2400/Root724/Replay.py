"""Replay exact first-pivot coverage under canonical (7,24)."""
import argparse
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
B = 10**2400
Q = 31280679788951
A_FACTORS = (2551, 2801, Q)
HISTORY = {76, 84, 86}
DONOR = R / 'AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz'
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight7ThirtyFour'))
from Recheck import C, Recheck, exact_absence_bound  # noqa: E402
sys.path.insert(0, str(R / 'ProofTreeV22'))
from BigPrime import PrimeRegistry  # noqa: E402


def sigma(p, h):
    return (p**(h+1)-1)//(p-1)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def domain():
    """Regenerate exact first cells and the bare monotone tail, not from the ledger."""
    a = sigma(7, 24)
    require(a == prod(A_FACTORS) and all(C.pc.prime64(q) for q in A_FACTORS)
            and Q == max(A_FACTORS) and Q % 4 == 3, 'root factorization')
    f = 1
    m = 7**24 * a
    live = []
    while m <= B:
        if f % 2 == 0:
            x = 7**24 * Q**f
            s = a * sigma(Q, f)
            d = s
            pool = 7 * Q
            while (g := gcd(d, pool)) > 1:
                d //= g
            if (s % 19 and s % 7**25 and s % Q**(f+1) and s <= 2*x and x*d <= B):
                live.append(f)
        f += 1
        m *= Q
    require(m // Q <= B < m, 'strict first exponent tail')
    return live, f


def historical(values):
    raw = DONOR.read_bytes()
    digest = sha256(raw).hexdigest()
    require(digest == 'aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9',
            'historical donor bytes changed')
    donor = json.loads(gzip.decompress(raw))
    tr = next(row['tree'] for row in donor['records'] if row['f'] == 78)
    pr = cache(Recheck(donor['ecpp'], donor['pocklington']).prime)
    children = {}
    for q, p in tr['owners']:
        children.setdefault(p, []).append(q)
    vertices = set(tr['roots']) | {q for q, _ in tr['owners']}
    results = {}
    for f in values[-8:]:
        rows = [(7, 24), (Q, f)]
        s = C.State(rows)
        require(not s.conflict and s.bad == (19,), 'incompatible historical seed')
        free = vertices - set(s.rows) - set(s.bad)
        roots = sorted(q for q in free if s.D % q == 0)
        todo, seen, edges = roots.copy(), set(roots), []
        while todo:
            p = todo.pop()
            for q in children.get(p, ()):
                if q in free and q not in seen:
                    todo.append(q)
                    seen.add(q)
                    edges.append((q, p))
        head = tr['head']
        C.validate_forest(s, roots, edges, head, pr)
        a = C.Forest(s, roots, edges, head).lower()[0]
        b = exact_absence_bound(rows, roots, edges, head, s.bad, B)
        require(a == b, 'historical integer bounds disagree')
        results[f] = {'floor': len(str(a))-1, 'strict': a > B, 'roots': len(roots), 'edges': len(edges)}
    require({f for f, row in results.items() if row['strict']} == HISTORY,
            'historical replay did not recover expected closures')
    return {'source_sha256': sha256(raw).hexdigest(), 'replayed': results}


def new_forest(values, path):
    raw = path.read_bytes()
    cert = json.loads(raw)
    require(set(cert) <= {'key', 'f', 'roots', 'owners', 'head', 'floor', 'ecpp'}
            and set(cert) >= {'key', 'f', 'roots', 'head', 'floor', 'ecpp'}, 'invalid new forest fields')
    f, roots, head = cert['f'], cert['roots'], cert['head']
    edges = cert.get('owners', [])
    require(cert['key'] == [7, 24] and type(f) is int and f in values and f not in HISTORY,
            'not a new directly compatible first valuation')
    require(type(roots) is list and len(roots) > 0 and all(type(q) is int and q > 2 for q in roots)
            and sorted(set(roots)) == roots and type(head) is int and 1 <= head <= 1024, 'invalid roots/head')
    require(type(edges) is list and all(type(e) is list and len(e) == 2 and
            all(type(q) is int and q > 2 for q in e) for e in edges), 'invalid owner edges')
    subjects = set(roots) | {q for q, _ in edges}
    require(set(cert['ecpp']) == {str(q) for q in subjects if q >= 2**64}, 'unused or missing ECPP subjects')
    pr = PrimeRegistry(cert['ecpp'])
    rows = [(7, 24), (Q, f)]
    s = C.State(rows)
    require(s.bad == (19,) and not s.conflict, 'new claim has unexpected exact scope')
    C.validate_forest(s, roots, edges, head, pr)
    a = C.Forest(s, roots, edges, head).lower()[0]
    b = exact_absence_bound(rows, roots, edges, head, s.bad, B)
    floor = len(str(a))-1
    require(a == b and a > B and type(cert['floor']) is int and floor == cert['floor'],
            'new forest certificate does not replay to the expected strict bound')
    return {'f': f, 'floor': floor, 'roots': len(roots), 'owner_edges': len(edges), 'head': head,
            'ecpp_subjects': len(pr.subjects), 'sha256': sha256(raw.replace(b'\r\n', b'\n')).hexdigest()}


def main():
    if not __debug__:
        raise SystemExit('historical dependency uses asserts; do not use -O')
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--domain-only', action='store_true')
    mode.add_argument('--new-only', action='store_true')
    args = p.parse_args()
    live, tail = domain()
    result = {'key': [7, 24], 'pivot': Q, 'domain': live, 'bare_tail': tail}
    if not args.domain_only:
        if not args.new_only:
            result['history'] = historical(live)
            result['historical_complete'] = sorted(HISTORY)
        proofs = [new_forest(live, path) for path in sorted(HERE.glob('Forest*.json'))]
        new = {record['f'] for record in proofs}
        require(len(new) == len(proofs) and new, 'missing new proofs or duplicate fiber')
        result.update(new_proofs=proofs, new_complete=sorted(new), key_closed=False, shards_claimed=0)
        if not args.new_only:
            remaining = sorted(set(live) - HISTORY - new)
            result.update(remaining=remaining, key_closed=not remaining)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
