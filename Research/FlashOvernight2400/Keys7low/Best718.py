"""Combine per-root donor subtrees for one open (7,18) first value; greedy hill-climb on the
exact FastForest lower bound.  Discovery only: final certification rebuilds Compose.Forest."""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State  # noqa: E402
from FastForest import FastForest  # noqa: E402
from PivotCheck import floor10, B  # noqa: E402

E, P = 18, 4534166740403


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def val(n, q):
    c = 0
    while n % q == 0:
        n //= q
        c += 1
    return c


def kids_of(row):
    kids = {}
    for q, z in row['owners']:
        kids.setdefault(z, []).append(q)
    return kids


def subtree(kids, root):
    edges, seen = [], {root}
    stack = [root]
    while stack:
        z = stack.pop()
        for c in kids.get(z, ()):
            if c in seen:
                continue
            seen.add(c)
            edges.append((c, z))
            stack.append(c)
    return edges


def bound(s, roots, owners, head=128):
    ff = FastForest(s, roots, list(owners.items()), head)
    v, mark = ff.lower()
    return v


def root_primes(h):
    fact = json.loads((HERE / 'factorized718.json').read_text(encoding='utf-8'))
    import sympy
    s = State([(7, E), (P, h)])
    out = []
    for q, c in fact[str(h)]['factors']:
        q = int(q)
        if q > 2 and q % 2 and s.D % q == 0 and sympy.isprime(q):
            out.append(q)
    return s, out


def build(h, head=128):
    pkt = load_packet()
    cases = pkt['cases']
    s, primes = root_primes(h)
    # candidate single-root donor forests
    cands = []
    for q in primes:
        best = None
        for hc in sorted(cases, key=int):
            row = cases[hc]
            if q not in row['roots']:
                continue
            edges = subtree(kids_of(row), q)
            # conflict-free alone trivially
            try:
                v = bound(s, [q], dict(edges), head)
            except Exception:
                continue
            if best is None or v > best[3]:
                best = (int(hc), q, edges, v)
        if best is not None:
            cands.append(best)
    # also full-subtree bundles from a single case for all its matching roots
    for hc in sorted(cases, key=int):
        row = cases[hc]
        roots = [q for q in primes if q in row['roots']]
        if len(roots) >= 2:
            kids = kids_of(row)
            owners = {}
            ok = True
            for q in roots:
                for c, z in subtree(kids, q):
                    if c in owners and owners[c] != z:
                        ok = False
                        continue
                    owners.setdefault(c, z)
            if ok:
                try:
                    v = bound(s, roots, owners, head)
                    cands.append((int(hc), 0, list(owners.items()), v, roots))
                except Exception:
                    pass
    cands.sort(key=lambda z: -z[3])
    print('h=%d primes=%d candidate bundles=%d' % (h, len(primes), len(cands)), flush=True)
    for c in cands[:5]:
        print('   case h=%s roots=%s owners=%d bits=%d' % (
            c[0], c[4] if len(c) > 4 else [c[1]], len(c[2]), c[3].bit_length()), flush=True)
    # start from best bundle, greedily add further bundles (merge owners with conflict first-wins)
    roots = set(cands[0][4]) if len(cands[0]) > 4 else {cands[0][1]}
    owners = dict(cands[0][2])
    cur = bound(s, sorted(roots), owners, head)
    improved = True
    while improved:
        improved = False
        for c in cands:
            rs = set(c[4]) if len(c) > 4 else {c[1]}
            e = dict(c[2])
            new_roots = roots | rs
            new_owners = dict(owners)
            conflict = False
            for ch, z in e.items():
                if ch in new_owners and new_owners[ch] != z:
                    conflict = True
                    break
                new_owners[ch] = z
            if conflict:
                continue
            V = set(new_roots) | set(new_owners)
            if not all(z in V for z in new_owners.values()):
                continue
            try:
                v = bound(s, sorted(new_roots), new_owners, head)
            except Exception:
                continue
            if v > cur:
                cur, roots, owners = v, new_roots, new_owners
                improved = True
                print('   add case h=%s -> roots=%d owners=%d bits=%d floor=%d' % (
                    c[0], len(roots), len(owners), cur.bit_length(), floor10(cur)), flush=True)
    return s, roots, owners, cur


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    hs = [int(x) for x in sys.argv[1:]] or [12]
    for h in hs:
        s, roots, owners, v = build(h)
        print('FINAL h=%d roots=%d owners=%d bits=%d floor=%d >B=%s' % (
            h, len(roots), len(owners), v.bit_length(), floor10(v), v > B), flush=True)
