"""Independent replay of the Keys1930 certificates for the exact key (19,30).

Run from the repository root:

    python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys1930/Verify1930.py

Stdlib only; the frozen baseline modules Compose (exact state / forest
accounting) and PrimeCheck (deterministic 64-bit Miller-Rabin and ECPP replay)
are used read-only.  No sympy, no discovery data, no file written.

The script re-derives from the single frozen input T = sigma(19^30):

  1. T is prime, and sigma(19^30) = T; the four second pivots divide their
     fibre D_f (Q2 primality by ECPP replay; Q1, Q12, Q18 are < 2^64);
  2. the bare first-pivot domain (23 exact values, monotone tail from 62);
  3. for each open first fibre f in {1,2,12,18} the exact second-pivot
     valuation set H_f (complete enumeration, tail) and every exact cell
     State (rows, D, base);
  4. every claimed CLOSED cell: rows -> exact State, D/base byte equality,
     roots are certified primes dividing D, owner edges are certified primes
     with a valid forest shape, and the frozen Compose.Forest lower bound is
     recomputed and compared with the certificate; it must be > 10^2400;
  5. the remaining cells are exactly the registered residual (exact state
     equality), so closed + residual = the full 214-cell partition.

Exit code 0 only if every assertion holds.  Run without -O (assertions are the
check itself); a broken certificate makes the relevant assertion fail or
raises inside the frozen kernel.
"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / 'Research'
sys.path.insert(0, str(R / 'Nov25/Compose'))
sys.path.insert(0, str(R / 'RootFiveNext'))
import Compose as C          # noqa: E402
import PrimeCheck as pc      # noqa: E402

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701
Q1 = 48837672001
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
Q12 = 130027
Q18 = 42409
PIVOT = {1: Q1, 2: Q2, 12: Q12, 18: Q18}
HERE = Path(__file__).resolve().parent
EDIR = R / 'DualKeyBreakthrough2400/E'


def live(s):
    from math import prod
    return (not s.conflict and s.base <= B and
            prod(C.sigma(z, f) for z, f in s.rows.items()) <= 2 * s.X)


def domain(P0, q):
    """Every admissible exact exponent of prime q above prefix P0 that is live."""
    s = C.State(P0)
    assert live(s) and s.D % q == 0
    c = C.valuation(s.D, q)
    scale = s.base // q**c
    cells = {}
    f = c
    while scale * q**f <= B:
        if s.possible(q, f, c):
            st = C.State(list(P0) + [(q, f)])
            if live(st):
                cells[f] = st
        f += 1
    return cells, f


def proven_prime(q, certs):
    if q < 2**64:
        assert pc.prime64(q), ('composite claimed prime', q)
        return True
    rows = certs.get(str(q))
    assert rows, ('missing ECPP chain', q)
    z = q
    for row in rows:
        assert row[0] == z, ('broken ECPP chain', q)
        z = pc.level(*row)
    assert pc.prime64(z), ('ECPP terminus not prime', q)
    return True


def main():
    assert __debug__, 'run with assertions enabled (no -O)'
    cov = json.loads((HERE / 'Coverage.json').read_text())
    closed = json.loads((HERE / 'certs/closed.json').read_text())
    resid = json.loads((HERE / 'Residual.json').read_text())['cells']
    edom = json.loads((EDIR / 'Domain.json').read_text())

    assert cov['key'] == [P, E]
    assert cov['pivot'] == str(T)
    print('certificate: %d closed cells, %d residual cells'
          % (len(closed), len(resid)), flush=True)

    certs = {str(T): edom['pivot_ecpp'],
             str(Q2): edom['fibers']['2']['second_pivot_ecpp']}

    # ---- (1) sigma(19^30) = T, primes and pivots ----------------------
    assert C.sigma(P, E) == T
    proven_prime(T, certs)
    proven_prime(Q2, certs)
    for q in (Q1, Q12, Q18):
        assert pc.prime64(q), ('pivot not prime', q)
    print('PASS  sigma(19^30)=T; T,Q2 prime by ECPP replay; Q1,Q12,Q18 <2^64 prime',
          flush=True)

    # ---- (2) bare first-pivot domain ----------------------------------
    bare, tail = domain([(P, E)], T)
    assert sorted(bare) == cov['first_domain'] == edom['first_domain']
    assert len(bare) == 23 and tail == cov['first_tail_first_h'] == 62
    assert sorted(cov['open_first']) == [1, 2, 12, 18]
    assert sorted(bare) == sorted(cov['historical_closed'] + cov['open_first'])
    print('PASS  exact first-pivot domain = 23 values, tail from 62; '
          'open first fibres = [1,2,12,18] (frozen E baseline)', flush=True)

    # ---- (3) exact second-pivot domains and all 214 cells --------------
    closed_by = {r['key']: r for r in closed}
    resid_by = {r['key']: r for r in resid}
    assert not (set(closed_by) & set(resid_by))
    cells = {}
    for f in (1, 2, 12, 18):
        s0 = C.State([(P, E), (T, f)])
        q = PIVOT[f]
        assert s0.D % q == 0
        hset, tail2 = domain([(P, E), (T, f)], q)
        rec = edom['fibers'][str(f)]
        assert str(s0.D) == rec['D'] and s0.D.bit_length() == rec['D_bits']
        assert sorted(hset) == rec['H'] == cov['fibers'][str(f)]['H']
        assert tail2 == cov['fibers'][str(f)]['tail_first_h']
        for h, st in sorted(hset.items()):
            key = '%d_%d' % (f, h)
            cells[key] = (st, f, h)
        print('PASS  f=%-2d exact H_f = %d values, tail from %d, cells rebuilt'
              % (f, len(hset), tail2), flush=True)
    assert len(cells) == 214
    names = sorted(set(closed_by) | set(resid_by))
    assert names == sorted(cells), (len(names), len(cells))
    print('PASS  214 exact cells; closed+residual = %d+%d covers all of them'
          % (len(closed), len(resid)), flush=True)

    # ---- (4) every closed cell: State, primes, forest bound ------------
    prime = lambda q: q < 2**64 and pc.prime64(q)      # noqa: E731
    for rec in closed:
        st, f, h = cells[rec['key']]
        assert rec['f'] == f and rec['h'] == h
        assert str(st.D) == rec['D'] and str(st.base) == rec['base']
        assert st.D.bit_length() == rec['D_bits']
        roots = [int(p) for p in rec['roots']]
        edges = [[int(q), int(z)] for q, z in rec['owners']]
        owners = {q: z for q, z in edges}
        V = set(roots) | set(owners)
        assert len(V) == rec['n_nodes'] == len(roots) + len(edges)
        for q in V:
            assert prime(q), ('node not a deterministic prime < 2^64', q)
        for q in roots:
            assert st.D % q == 0, ('root not compelled by D', q)
        for q in owners:
            assert st.D % q != 0, ('owner prime divides D', q)
        C.validate_forest(st, roots, edges, rec['head'], prime)
        low, mark = C.Forest(st, roots, owners, rec['head']).lower()
        assert low == int(rec['forest_bound']), ('forest bound mismatch', rec['key'])
        assert low > B, ('closed cell bound <= 10^2400', rec['key'])
        print('PASS  cell %-7s D=%4d bits, %3d roots + %3d edges, bound %4d bits > %d'
              % (rec['key'], st.D.bit_length(), len(roots), len(edges),
                 low.bit_length(), B.bit_length()), flush=True)

    # ---- (5) residual cells are exact and disjoint ---------------------
    for rec in resid:
        st, f, h = cells[rec['key']]
        assert rec['f'] == f and rec['h'] == h
        assert str(st.D) == rec['D'] and str(st.base) == rec['base']
    print('PASS  residual %d cells: exact states match the rebuilt partition'
          % len(resid), flush=True)

    print(flush=True)
    print('STATUS: (19,30) is NOT fully closed; %d of 214 cells are excluded.'
          % len(closed), flush=True)
    print('  Each closed cell is one complete counterexample prefix and is '
          'strictly > 10^2400.', flush=True)
    print('  No probable prime and no uncertified composite is used for any '
          'exclusion.', flush=True)

    # ---- (6) optional: replay the frozen packet closing the other 19 fibres
    if '--history' in sys.argv[1:]:
        import time
        t0 = time.time()
        sys.path.insert(0, str(R / 'Night2400'))
        from VerifyFibers import verify as verify_packet    # noqa: E402
        rep = verify_packet(R / 'Night2400/Fibers19x30.json.gz')
        assert rep['domain'] == cov['first_domain']
        assert rep['covered'] == sorted(cov['historical_closed'])
        assert rep['open'] == [1, 2, 12, 18]
        print('PASS  frozen Night2400 packet replayed: 19 first fibres closed, '
              'open = [1,2,12,18] (%.0fs)' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
