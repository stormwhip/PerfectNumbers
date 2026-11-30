"""Subtree transplant: for each open h, reuse the forests of closed cases rooted at the SAME
primes (the closed packet's D-factorization overlaps ours), then evaluate the exact bound."""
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
OPEN = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def val(n, q):
    c = 0
    while n % q == 0:
        n //= q
        c += 1
    return c


def subtrees(row):
    kids = {}
    for q, z in row['owners']:
        kids.setdefault(z, []).append(q)
    return kids


def descendants(kids, q):
    out = []
    stack = list(kids.get(q, ()))
    while stack:
        c = stack.pop()
        out.append(c)
        stack.extend(kids.get(c, ()))
    return out


def main():
    pkt = load_packet()
    cases = pkt['cases']
    fact = json.loads((HERE / 'factorized718.json').read_text(encoding='utf-8'))
    for h in OPEN:
        s = State([(7, E), (P, h)])
        primes = []
        for q, c in fact[str(h)]['factors']:
            q = int(q)
            if q > 2 and q % 2 and s.D % q == 0:
                primes.append(q)
        primes = set(primes)
        # which closed cases provide a subtree for each prime
        owners = {}
        used_roots = set()
        for hc in sorted(cases, key=int):
            row = cases[hc]
            kids = subtrees(row)
            for q in row['roots']:
                if q not in primes:
                    continue
                sub = descendants(kids, q)
                # add edges q and subtree if no conflicts
                cand = [(c, q) for c in sub]
                d = {c: q for c, q in cand}
                conflicts = [c for c in d if c in owners]
                add = {c: q for c, q in d.items() if c not in owners}
                if add:
                    used_roots.add(q)
                    owners.update(add)
        # prune owner edges whose parent is not in nodes
        V = set(used_roots) | set(owners)
        owners = {c: z for c, z in owners.items() if z in V or z in used_roots}
        V = set(used_roots) | set(owners)
        roots = sorted(used_roots)
        # check heads/nesting: cycles could appear if conflicts resolved badly
        ok = True
        for c, z in owners.items():
            if c not in V:
                ok = False
        if not roots:
            print('h=%2d no transplantable roots (D primes known=%d)' % (h, len(primes)), flush=True)
            continue
        try:
            ff = FastForest(s, roots, list(owners.items()), 128)
            v, mark = ff.lower()
            print('h=%2d Dprimes=%2d roots_used=%2d owners=%5d bound_bits=%5d floor=%d >B=%s' % (
                h, len(primes), len(roots), len(owners), v.bit_length(), floor10(v), v > B),
                flush=True)
        except Exception as ex:
            print('h=%2d eval failed' % h, type(ex).__name__, ex, flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
