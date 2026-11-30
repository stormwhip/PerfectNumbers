"""(7,12) full-key toolkit: frozen Compose forest replay over a union of genuine 7:12 donor edges.

All numbers are exact integers; no probable primes are accepted: every node prime is either
< 2^64 (deterministic) or has an ECPP/Pocklington certificate replayable by Recheck.
"""
import sys, json, gzip
from pathlib import Path
from functools import cache
from math import gcd, prod

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]  # Research/
NB = R / 'DualKeyBreakthrough2400/A/Next712'
UE = R / 'UnifiedEvening2400/B'
CE = R / 'Conserved2400/E'
sys.path.insert(0, str(NB))
from Domain import space
from Local import A

C = A.C
B = 10 ** 2400
Q = 16148168401
T = (Q ** 13 - 1) // (Q - 1) // 13
L = 3453283


def sig(p, h):
    return (p ** (h + 1) - 1) // (p - 1)


def val(x, p):
    v = 0
    while x % p == 0:
        x //= p
        v += 1
    return v


def build_bank(extra_sources=('all_712',), include_foreign=False):
    """Return (P_all set, ecpp dict, edge list). edges are (q,z) owner hints."""
    P, ecpp, edges = set(), {}, []

    def add_ecpp(d):
        for k, v in d.items():
            if isinstance(k, str) and k.isdigit() and isinstance(v, list):
                ecpp.setdefault(k, v)
        for p in d.get('primes', []) if isinstance(d, dict) else ():
            P.add(p)

    # --- genuine (7,12) historical trees ---
    for pth in sorted(UE.glob('Seven-12-*.json.gz')):
        d = json.loads(gzip.decompress(pth.read_bytes()))
        add_ecpp(d.get('ecpp', {}))
        edges += [tuple(e) for e in d.get('edges', [])]
        P.update(d.get('roots', []))
    for pth in sorted(UE.glob('Tail7-*.json.gz')):
        d = json.loads(gzip.decompress(pth.read_bytes()))
        add_ecpp(d.get('ecpp', {}))
        edges += [tuple(e) for e in d.get('edges', [])]
        P.update(d.get('roots', []))
    for pth in sorted(CE.glob('Growth-712-*.json')):
        d = json.loads(pth.read_bytes())
        add_ecpp(d.get('ecpp', {}))
        edges += [tuple(e) for e in d.get('extra', [])]
    # --- frozen Next712 packets: their per-case grafts are also genuine 7:12 edges ---
    for name in ('Pack1.json', 'Pack2.json', 'Donors1.json', 'Fiber1.json', 'Fiber2.json',
                 'Fiber3.json', 'Transfer1.json', 'Transfer2.json'):
        d = json.loads((NB / name).read_bytes())
        add_ecpp(d.get('ecpp', {}))
        P.update(d.get('primes', []))
        for tag, row in d.get('rows', {}).items():
            P.update(row.get('forced', []))
            P.update(row.get('pool', []))
            if 'pivot' in row:
                P.add(row['pivot'])
            for case in row.get('cases', {}).values():
                P.update(case.get('roots', []))
                P.update(case.get('bad', []))
                edges += [tuple(e) for e in case.get('change', [])]
            for case in row.get('closed', {}).values() if isinstance(row.get('closed'), dict) else ():
                P.update(case.get('forced', []))
                P.update(case.get('pool', []))
                for sub in case.get('cases', {}).values():
                    P.update(sub.get('roots', []))
                    edges += [tuple(e) for e in sub.get('change', [])]
    # --- shared certified prime banks already verified in frozen packets ---
    for pth in [NB / 'Bank.json']:
        d = json.loads(pth.read_bytes())
        add_ecpp(d.get('ecpp', {}))
        P.update(d.get('primes', []))
    for pth in [UE / n for n in ('ExtraChains.json', 'SplitChains.json', 'GrowChains.json')] + \
               [CE / n for n in ('Chains.json', 'NextChains.json', 'Small3Chains.json')]:
        if pth.exists():
            add_ecpp(json.loads(pth.read_bytes()))
    if include_foreign:
        for name in ('Primes.json', 'More.json', 'Branch.json', 'ThirdPrimes.json'):
            pth = R / 'DualKeyBreakthrough2400/A' / name
            if pth.exists():
                d = json.loads(pth.read_bytes())
                add_ecpp(d.get('ecpp', {}))
                P.update(d.get('primes', []))
        for pth in (CE / 'NextBank.json', CE / 'NextChains.json', CE / 'Factors.json'):
            d = json.loads(pth.read_bytes())
            if isinstance(d, dict) and all(isinstance(v, list) for v in d.values()):
                for v in d.values():
                    P.update(p for p in v if isinstance(p, int))
            add_ecpp(d)
    P.update(int(k) for k in ecpp)
    P.update(q for q, z in edges)
    P.update(z for q, z in edges)
    # one parent per child: keep the first (all are hints; correctness comes from the kernel)
    seen, uniq = set(), []
    for q, z in edges:
        if q not in seen:
            seen.add(q)
            uniq.append((q, z))
    return P, ecpp, uniq


@cache
def checker():
    """Combined deterministic primality: repository frozen universe + (7,12) certs."""
    from Local import universe
    P, ecpp, edges = build_bank()
    _ps, _adj, ck_hist = universe()
    ck_new = A.cache(A.Recheck(ecpp, A.old['pocklington']).prime)

    def ck(p):
        if p >= 2 ** 64 and str(p) in ecpp:
            return ck_new(p)
        return ck_hist(p)
    return ck


@cache
def prime_checker():
    return checker()


@cache
def graph():
    from Local import universe
    P, ecpp, edges = build_bank()
    ps, _adj0, _ck = universe()
    P |= ps
    adj = {}
    for q, z in edges:
        adj.setdefault(z, []).append(q)
    return P, adj


def state(pk, bad=()):
    return C.State(pk, absent=tuple(b for b in bad if b != 19))


def forest(pk, bad=(), head=128, present=(), extra_roots=(), max_roots=None, verbose=False):
    """Maximal re-rooted union forest for the exact prefix pk. Returns (lower_bound, info)."""
    ck = prime_checker()
    P, adj = graph()
    s = state(pk, bad)
    assert not s.conflict, ('conflict', pk, bad)
    fixed = set(s.rows) | set(s.bad)
    roots = [p for p in P if p not in fixed and s.D % p == 0]
    roots.sort()
    for p in extra_roots:
        if p not in fixed and p not in roots:
            roots.append(p)
    if max_roots is not None and len(roots) > max_roots:
        roots = roots[:max_roots]
    free = P - fixed
    seen = set(roots)
    edge = []
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in adj.get(z, ()):
            if q in seen or q not in free:
                continue
            if s.D % q == 0:
                continue  # must be a root, not a child
            seen.add(q)
            edge.append((q, z))
            stack.append(q)
    bad_nodes = [p for p in seen if not ck(p)]
    if bad_nodes:
        raise AssertionError(('uncertified node', bad_nodes[:3]))
    C.validate_forest(s, roots, edge, head, ck)
    lb = C.Forest(s, roots, edge, head).lower()[0]
    info = dict(tag=None, roots=len(roots), edges=len(edge), nodes=len(seen),
                lb=lb, floor=lb.bit_length() - 1, n=sum(e % 2 for p, e in pk))
    if verbose:
        print(info, flush=True)
    return lb, info


def row_prefix(tag, cells=space()):
    return cells[tag]


def residual():
    return json.loads((NB / 'Residual.json').read_bytes())['remaining']


if __name__ == '__main__':
    assert __debug__
    P, ecpp, edges = build_bank()
    print('bank: primes', len(P), 'ecpp', len(ecpp), 'edges', len(edges))
    ck = prime_checker()
    print('sample ck', [ck(p) for p in sorted(P)[:5]])
