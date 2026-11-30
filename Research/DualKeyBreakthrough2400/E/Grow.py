"""Owner-graph growth for exact (19,30) remaining fibers.

Replicates the frozen Compose scout loop without external hint caches: witness
cofactors of sigma(z^f) are factored locally and their prime divisors become
owner edges.  Exploration only; final certificates re-checked by Verify.
"""
from pathlib import Path
import sys, time
from math import gcd, prod
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'Research/Nov25/Compose'))
import Compose as C
from sympy import factorint, isprime

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701
F1 = [24229, 32579, 886799, 327689, 10857851, 48837672001]
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977


def factor_cached(z, f, limit=10**7):
    """Prime divisors of sigma(z,f) found by sympy factorint (limit for effort)."""
    S = C.sigma(z, f)
    try:
        fs = factorint(S, limit=limit)
    except Exception:
        return []
    return [int(r) for r in fs if int(r) > 2]


def grow(s, roots, head=64, rounds=12, limit=10**6, maxsz=2**64, log=print):
    roots = sorted(roots)
    owners = {}
    best = 0
    t0 = time.time()
    for rnd in range(rounds+1):
        F = C.Forest(s, roots, sorted(owners.items()), head, record=True)
        b, mark = F.lower()
        log('  round %2d: lower bits %5d (>B %s) owners %4d %.1fs' %
            (rnd, b.bit_length(), b > B, len(owners), time.time()-t0))
        if b > best: best = b
        if b > B: return b, roots, owners
        # witness nodes with unfactored cofactor
        wit = list(F.witness(mark))
        added = 0
        for z, f, cof in wit:
            if cof <= 1: continue
            divs = factor_cached(z, f, limit)
            for q in divs:
                if q in owners or q in roots: continue
                if q in s.rows or q in s.bad or q in s.present: continue
                if s.D % q == 0: continue
                if q >= 2**64 and not isprime(q): continue
                owners[q] = z; added += 1
        if not added:
            log('  no growth possible (witness nodes %d)' % len(wit))
            break
    return best, roots, owners


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'f1'
    if which == 'f1':
        s = C.State([(P, E), (T, 1)])
        print('f=1 base bits %d fixed_euler %s' % (s.base.bit_length(), s.fixed_euler))
        b, roots, owners = grow(s, F1, head=64, rounds=14, limit=10**6)
        print('FINAL f=1 lower bits', b.bit_length(), '>B', b > B,
              'owners', len(owners), 'roots', roots)
        print('owner primes bits:', sorted(set(q.bit_length() for q in owners)))


if __name__ == '__main__':
    main()
