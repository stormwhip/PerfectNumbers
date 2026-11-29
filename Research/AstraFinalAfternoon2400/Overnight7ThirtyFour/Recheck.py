import sys
sys.setrecursionlimit(300000)
"""Independent rechecker for the sealed Overnight7ThirtyFour (7,34) packet.

Second implementation, deliberately built on the repository's frozen sealed
machinery (Seven/VerifyForest domain kernel, Session20261126/PivotCheck
Compose.Forest recurrence, Night2400/A/MaskedForest exact_absence_bound
recurrence, NightSevenForest/Release/PrimeCheck 64-bit primality and projective
ECPP step) and a separately written Pocklington checker.

Run:
  python -I -S -B -X int_max_str_digits=0 Recheck.py <sealed.json.gz>
"""
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(HERE), str(R / 'AstraFinalAfternoon2400/Seven'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from VerifyForest import child_domain, exact_state, C, B   # frozen domain kernel
from MaskedForest import exact_absence_bound                # second recurrence
from PrimeCheck import prime64, level                       # frozen primitives
from Propagation import sigma                                # noqa: E402

T = 77192844961
RESIDUAL = (1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58,
            60, 66, 72, 78)


class Recheck:
    def __init__(self, ecpp, pock):
        self.ecpp = ecpp
        self.pock = pock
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
                rows = self.ecpp[str(n)]
                assert rows
                for row in rows:
                    assert row[0] == n
                    n = level(*row)
            assert prime64(n)
            self.done.add(p)
            return True
        assert str(p) in self.pock, ('no certificate', p)
        self.used_pock.add(p)
        rec = self.pock[str(p)]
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


def main():
    assert __debug__
    doc = json.loads(gzip.decompress(Path(sys.argv[1]).read_bytes()))
    assert set(doc) == {'key', 'ban', 'open', 'records', 'ecpp',
                        'pocklington'}
    assert doc['key'] == [7, 34] and doc['ban'] == [19]
    # frozen exact domain: 78 directly live firsts, strict raw tail 217
    domain, tail = child_domain([(7, 34)], (19,), T)
    assert len(domain) == 78 and tail == 217 and max(map(int, domain)) == 108
    factor = prod((29, 2801, 4733, 2127431041, T))
    assert sigma(7, 34) == factor
    book = Recheck(doc['ecpp'], doc['pocklington'])
    open_firsts = set(doc['open'])
    assert open_firsts <= set(map(int, domain))
    seen = set()
    floors = []
    for rec in doc['records']:
        assert set(rec) == {'f', 'P', 'bad', 'tree'}
        f = rec['f']
        rows = list(map(tuple, rec['P']))
        assert rows == domain[str(f)], ('exact prefix mismatch', f)
        assert f not in seen and rec['bad'] == [19] and f not in open_firsts
        seen.add(f)
        s = C.State(rows)
        assert not s.conflict and s.bad == (19,)
        t = rec['tree']
        assert set(t) == {'type', 'roots', 'owners', 'head'} and t['type'] == 'forest'
        roots = t['roots']
        owners = [tuple(x) for x in t['owners']]
        assert len(set(roots)) == len(roots) and roots
        V = set(roots) | {q for q, _ in owners}
        assert len(V) == len(roots) + len(owners)
        for p in V:
            assert p > 2 and p not in s.rows and p not in s.bad
            book.prime(p)
        assert all(s.D % p == 0 for p in roots)
        assert all(s.D % q for q, _ in owners)
        assert all(z in V for _, z in owners)
        kids = {q: [] for q in V}
        for q, z in owners:
            kids[z].append(q)
        reached = set()
        stack = list(roots)
        while stack:
            z = stack.pop()
            assert z not in reached
            reached.add(z)
            stack.extend(kids[z])
        assert reached == V
        C.validate_forest(s, roots, owners, t['head'], book.prime)
        a = C.Forest(s, roots, owners, t['head']).lower()[0]
        b = exact_absence_bound(rows, roots, owners, t['head'], (19,), B)
        assert min(a, b) > B, ('not strict', f, a, b)
        floors.append(min(len(str(a)), len(str(b))) - 1)
        print('RECHECK first %2d  Compose 10^%d  absence 10^%d'
              % (f, len(str(a)) - 1, len(str(b)) - 1), flush=True)
    assert not (seen & open_firsts)
    assert seen | open_firsts == set(RESIDUAL), (
        'residual partition mismatch', sorted((seen | open_firsts) ^ set(RESIDUAL)))
    assert book.used_ecpp <= set(int(k) for k in doc['ecpp'])
    assert book.used_pock <= set(int(k) for k in doc['pocklington'])
    tag = 'COMPLETE' if not open_firsts else 'PARTIAL'
    print('RECHECK PASS %s (7,34): %d/%d residual firsts strict, OPEN=%s, '
          'minimum floor 10^%d; ECPP %d Pocklington %d; sha256 %s'
          % (tag, len(seen), len(RESIDUAL), sorted(open_firsts), min(floors),
             len(book.used_ecpp), len(book.used_pock),
             sha256(Path(sys.argv[1]).read_bytes()).hexdigest()), flush=True)


if __name__ == '__main__':
    main()

