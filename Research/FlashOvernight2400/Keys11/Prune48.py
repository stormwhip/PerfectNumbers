"""Prune a (11,48) cell certificate forest to the edges actually activated during the
bound computation; the pruned forest's frozen bound is identical, but certificates and
replays become dramatically smaller.  Discovery only; Verify11 replays the frozen core."""
import sys, json, gzip
from pathlib import Path
from functools import cache
from math import gcd, prod
H = Path(__file__).resolve().parent
B_DIR = H.parents[1] / 'DualKeyBreakthrough2400/B'
sys.path.insert(0, str(B_DIR))
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from Heads1148 import C, T, B, K
from FastForest import FastForest


class RecordingFastForest(FastForest):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.used = set()
        self.usednodes = set()

    def node(self, z, h, m):
        key = (z, h, m)
        if key in self.memo:
            return self.memo[key]
        if m == 1:
            ms = ((0, False),) if self.s.fixed_euler else ((3, False), (2, True))
            result = min((self.node(z, h, k), k) for k, sp in ms if not sp or self.euler(z))
            self.memo[key] = result[0]
            return result[0]
        sp = m == 2
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        best = B + 1
        count = 0
        self.usednodes.add(z)
        while count < self.head:
            size, Cv = self.entry(z, f)
            if size >= best:
                break
            if self.permitted(z, f):
                count += 1
                S = self.sigma_odd_safe(z, f)
                value = size * Cv
                marked = None
                live = gcd(S, self.U2[z])
                for q in (self.kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    self.used.add((q, z))
                    a = self.valuation_safe(S, q)
                    full = self.node(q, a, 0)
                    value *= full
                    if m == 3:
                        r = full - self.node(q, a, 1)
                        if r > 0 and marked is None:
                            marked = (q, a, full, r)
                        elif r > 0 and r * marked[2] > marked[3] * full:
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value // marked[2] * (marked[2] - marked[3])
                if value < best:
                    best = value
            f += step
        size, Cv = self.entry(z, f)
        if size < best:
            best = size
        self.memo[key] = best
        return best

    def sigma_odd_safe(self, z, f):
        S = (z ** (f + 1) - 1) // (z - 1)
        return S // (2 if f % 2 else 1)

    def valuation_safe(self, x, q):
        v = 0
        while x % q == 0:
            x //= q
            v += 1
        return v


def prune_cert(cert, h=None):
    f = cert['first']
    if h is None:
        h = cert.get('h')
    P = [(11, 48), (T, f), (K[f], h)]
    s = C.State(P)
    roots = cert['roots']
    owners = [(int(q), int(z)) for q, z in cert['owners']]
    head = cert['head']
    ff = RecordingFastForest(s, roots, owners, head)
    v, mark = ff.lower()
    used = ff.used
    keep = [(q, z) for q, z in owners if (q, z) in used]
    # keep roots; every kept child must be reachable from a kept node chain
    kids = {}
    for q, z in keep:
        kids.setdefault(z, []).append(q)
    seen = set(roots)
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in kids.get(z, ()):
            if q in seen:
                continue
            seen.add(q)
            stack.append(q)
    keep = [(q, z) for q, z in keep if q in seen and z in seen]
    nodes = set(roots) | {q for q, z in keep} | {z for q, z in keep}
    ecpp_all = cert.get('ecpp', {})
    ecpp = {str(q): ecpp_all[str(q)] for q in nodes if q >= 2 ** 64 and str(q) in ecpp_all}
    missing = [q for q in nodes if q >= 2 ** 64 and str(q) not in ecpp]
    out = dict(key=[11, 48], first=f, pivot=K[f], roots=roots, owners=[[q, z] for q, z in keep],
               head=head, ecpp=ecpp, missing_ecpp=missing)
    return out, len(owners), len(keep), len(nodes), len(ecpp), v


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    src = H / 'certs'
    dst = src
    files = sys.argv[1:] or sorted(p.name for p in src.glob('cell48_*.json'))
    for name in files:
        p = src / name
        cert = json.loads(p.read_bytes())
        out, n0, n1, nn, ne, v = prune_cert(cert)
        (dst / name).write_text(json.dumps(out, separators=(',', ':')) + '\n')
        print(name, 'edges', n0, '->', n1, 'nodes', nn, 'ecpp', ne,
              'missing', len(out['missing_ecpp']), 'fast_floor', len(str(v)) - 1, flush=True)
