"""Root-7 donor bank + transplantable exact forest assessment for low keys.

Discovery side: builds a union of *genuine* primality certificates and owner-edge hints
from frozen root-7/11 forest packets; a hint edge is only ever a candidate (q,z).  The
frozen Compose kernel decides activation from actual divisibility, and every prime used
in a final certificate is re-checked (64-bit deterministic or ECPP/Pocklington replay).

Run as a module (imported by Assess*.py) or `python ... Bank7low.py` to print bank stats.
"""
import glob
import gzip
import json
import sys
from functools import cache
from math import gcd, prod
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'NightSevenForest/Release'))
from PrimeCheck import prime64, level   # noqa: E402

B = 10 ** 2400


class Book:
    """Deterministic primality book for an explicit certificate bundle."""

    def __init__(self, ecpp=None, pock=None):
        self.ecpp = dict(ecpp or {})
        self.pock = dict(pock or {})
        self.done = set()
        self.used_ecpp = set()
        self.used_pock = set()

    def prime(self, p):
        if p < 2 ** 64:
            assert prime64(p), ('not a 64-bit prime', p)
            return True
        if p in self.done:
            return True
        if str(p) in self.ecpp:
            self.used_ecpp.add(p)
            n = p
            while n >= 2 ** 64:
                assert str(n) in self.ecpp, ('chain node lacks cert', n)
                self.used_ecpp.add(n)
                rows = self.ecpp[str(n)]
                assert rows
                for row in rows:
                    assert row[0] == n
                    n = level(*row)
            assert prime64(n)
            self.done.add(p)
            return True
        rec = self.pock.get(str(p))
        assert rec is not None, ('no certificate', p)
        self.used_pock.add(p)
        fac = [(int(q), int(e)) for q, e in rec['factors']]
        F = prod(q ** e for q, e in fac)
        assert (p - 1) % F == 0 and F * F > p
        for q, _e in fac:
            self.prime(q)
        wit = {int(q): int(a) for q, a in rec['witness'].items()}
        assert set(wit) == {q for q, _e in fac}
        for q, _e in fac:
            a = wit[q]
            assert pow(a, p - 1, p) == 1
            assert gcd(pow(a, (p - 1) // q, p) - 1, p) == 1
        self.done.add(p)
        return True


def _add_ecpp(ecpp, d):
    for k, v in d.items():
        if isinstance(k, str) and k.isdigit() and isinstance(v, list):
            ecpp.setdefault(k, v)


def _add_pock(pock, d):
    for k, v in d.items():
        if isinstance(k, str) and k.isdigit() and isinstance(v, dict) and 'factors' in v:
            pock.setdefault(k, v)


def _edges_from_tree(tree, out):
    for q, z in tree.get('owners', []):
        out.append((int(q), int(z)))


def build():
    """Return dict(primes=set, ecpp=dict, pock=dict, adj=dict parent->[children])."""
    P, ecpp, pock, edges = set(), {}, {}, []

    def rows_of_file(path):
        d = json.loads(gzip.decompress(Path(path).read_bytes()))
        _add_ecpp(ecpp, d.get('ecpp', {}))
        _add_pock(pock, d.get('pocklington', {}))
        return d

    # 1) NightSevenForest release rows: top-level forests for (7,e),(11,e)
    for path in sorted(glob.glob(str(R / 'NightSevenForest/Release/Forest*.json.gz'))):
        d = rows_of_file(path)
        for row in d.get('rows', []):
            if 'owners' not in row:
                continue
            rs = [int(x) for x in row['roots']]
            for z in rs:
                P.add(z)
            for q, z in row['owners']:
                edges.append((int(q), int(z)))
            P.update(int(q) for q, _ in row['owners'])
        P.update(int(k) for k in ecpp)

    # 2) Sealed (7,34) packets: 11 + 5 complete first-fiber forests
    for name in ('Sealed7x34v2.json.gz', 'Sealed7x34.json.gz'):
        path = R / 'AstraFinalAfternoon2400/Overnight7ThirtyFour' / name
        if not path.exists():
            continue
        d = rows_of_file(path)
        for rec in d.get('records', []):
            t = rec['tree']
            for z in t.get('roots', []):
                P.add(int(z))
            _edges_from_tree(t, edges)
            for q, z in t.get('owners', []):
                P.add(int(q))
        P.update(int(k) for k in ecpp)

    # 3) Astra root-seven forests: records with tree
    for path in sorted(glob.glob(str(R / 'AstraFinalAfternoon2400/Seven/Forest*.json.gz'))):
        d = rows_of_file(path)
        for rec in d.get('records', []):
            t = rec.get('tree', {})
            for z in t.get('roots', []):
                P.add(int(z))
            _edges_from_tree(t, edges)
            for q, z in t.get('owners', []):
                P.add(int(q))
        P.update(int(k) for k in ecpp)

    # 4) UnifiedEvening B: root-7 tail and 7-12 fiber forests (edges/roots forms)
    for path in sorted(glob.glob(str(R / 'UnifiedEvening2400/B/Seven-12-*.json.gz'))) + \
            sorted(glob.glob(str(R / 'UnifiedEvening2400/B/Tail7-*.json.gz'))):
        d = rows_of_file(path)
        for z in d.get('roots', []):
            P.add(int(z))
        for q, z in d.get('edges', []):
            edges.append((int(q), int(z)))
        P.update(int(q) for q, _ in d.get('edges', []))
        P.update(int(k) for k in ecpp)

    # 5) this round's accepted (7,12) certificates
    for path in sorted(glob.glob(str(R / 'FlashOvernight2400/712/certs/accepted_*.json'))):
        d = json.loads(Path(path).read_bytes())
        _add_ecpp(ecpp, d.get('ecpp', {}))
        for z in d.get('roots', []):
            P.add(int(z))
        for q, z in d.get('owners', []):
            edges.append((int(q), int(z)))
            P.add(int(q))
        P.update(int(k) for k in ecpp)

    # 6) other accepted forest certificates from this round (keys-11 growth banks)
    for path in sorted(glob.glob(str(R / 'FlashOvernight2400/Keys11/certs/*.json'))) + \
            sorted(glob.glob(str(R / 'FlashOvernight2400/Keys11/Work/*.json'))):
        try:
            d = json.loads(Path(path).read_bytes())
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        _add_ecpp(ecpp, d.get('ecpp', {}))
        for z in d.get('roots', []):
            if isinstance(z, int):
                P.add(z)
        for q, z in d.get('owners', d.get('edges', [])):
            if isinstance(q, int) and isinstance(z, int):
                edges.append((q, z))
                P.add(q)
        P.update(int(k) for k in ecpp if k.isdigit())

    # adjacency (multiple parents allowed as hints; BFS picks one)
    adj = {}
    for q, z in edges:
        adj.setdefault(z, []).append(q)
    for z in adj:
        adj[z] = list(dict.fromkeys(adj[z]))
    P.update(int(k) for k in ecpp if k.isdigit())
    P.update(q for q, _ in edges)
    P.update(z for _, z in edges)
    return dict(primes=P, ecpp=ecpp, pock=pock, adj=adj, n_edges=len(edges))


@cache
def bank():
    return build()


if __name__ == '__main__':
    import time
    t0 = time.time()
    bk = bank()
    print('bank primes', len(bk['primes']), 'ecpp', len(bk['ecpp']), 'pock', len(bk['pock']),
          'edges', bk['n_edges'], 'parents', len(bk['adj']), 'build sec', round(time.time() - t0, 1),
          flush=True)
    sub = sorted(p for p in bk['primes'] if p < 2 ** 64)
    big = sorted(p for p in bk['primes'] if p >= 2 ** 64)
    print('64-bit', len(sub), 'big', len(big), 'big without cert',
          sum(1 for p in big if str(p) not in bk['ecpp'] and str(p) not in bk['pock']), flush=True)
