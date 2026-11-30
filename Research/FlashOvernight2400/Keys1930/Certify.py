"""Build the (19,30) certificate set.

Inputs (produced in this directory):
  Cells.json   exact rebuilt 214 cells with D, base, certified factorisation to 1e7
  Growth.json  per-cell witness-driven forest graphs (roots/owners/head) and
               best round bound

Outputs:
  certs/closed.json  every cell whose exact integer lower bound is > 10^2400
  Residual.json      the remaining exact cells with their best known lower bound
  Coverage.json      first-pivot domain, open fibres, second-pivot exact sets

For every closed cell the certificate is:
  * rows => exact State (Compose.State), exact D and base;
  * roots = certified primes dividing D (all < 2^64, deterministic MR);
  * owners = child->parent edges (all primes < 2^64) for Compose.Forest;
  * head, and the exact integer Forest.lower() bound.
The bound is a valid lower bound for N by the frozen forest accounting; it is
recomputed by Verify1930.py from the frozen baseline modules only.
"""
from pathlib import Path
import json
import sys
from math import prod

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C
import PrimeCheck as pc

B = Lib.B
HEAD = 32


def main():
    cells = json.loads((HERE / 'Cells.json').read_text())
    growth = json.loads((HERE / 'Growth.json').read_text())
    dom = json.loads((Lib.R / 'DualKeyBreakthrough2400/E/Domain.json').read_text())

    closed = []
    resid = []
    for key in sorted(cells, key=lambda k: tuple(map(int, k.split('_')))):
        c = cells[key]
        g = growth[key]
        rows = [(int(z), int(e)) for z, e in c['rows']]
        st = C.State(rows)
        assert str(st.D) == c['D'] and str(st.base) == c['base']
        roots = [int(p) for p, d in c['known']]
        owners = {int(q): int(z) for q, z in g['owners']}
        edges = [[q, z] for q, z in owners.items()]
        V = set(roots) | set(owners)
        for q, z in owners.items():
            assert z in V and q not in roots
            assert st.D % q != 0
        prime = pc.prime64
        C.validate_forest(st, roots, edges, HEAD, prime)
        low, mark = C.Forest(st, roots, owners, HEAD).lower()
        base = st.base
        U = int(c['U'])
        fixed = st.fixed_euler
        # kernel-prime parity gain (only needed if the forest bound alone fails)
        if U != 1 and not c['U_square'] and (fixed or U % 4 == 3):
            K = Lib.next_prime_above(int(c['sieve']))
        else:
            K = 1
        eul = int(c['bound'])
        if low > B:
            method, total = 'forest', low
        elif eul > B:
            method, total = 'euler', eul
        elif low * K > B:
            method, total = 'forest_kernel', low * K
        else:
            method, total = max((('forest', low), ('euler', eul),
                                 ('forest_kernel', low * K)), key=lambda t: t[1])
        rec = {
            'key': key, 'f': int(c['f']), 'h': int(c['h']),
            'rows': c['rows'], 'D': c['D'], 'D_bits': int(c['D_bits']),
            'base': c['base'], 'base_bits': int(c['base_bits']),
            'roots': roots, 'owners': edges, 'head': HEAD,
            'n_nodes': len(V), 'forest_bound': str(low),
            'forest_bits': low.bit_length(),
            'euler_bound': str(eul), 'euler_bits': eul.bit_length(),
            'kernel_prime': str(K), 'total': str(total),
            'total_bits': total.bit_length(), 'method': method,
            'fixed_euler': bool(fixed),
        }
        if method in ('euler', 'forest_kernel'):
            rec['U'] = c['U']
            rec['U_bits'] = int(c['U_bits'])
            rec['U_mod4'] = int(c['U_mod4'])
            rec['U_square'] = bool(c['U_square'])
            rec['sieve'] = int(c['sieve'])
        if total > B:
            closed.append(rec)
        else:
            resid.append(rec)

    # ---- coverage data (frozen E/Domain.json is the registered baseline) ----
    hsets = {}
    for f in (1, 2, 12, 18):
        hsets[f] = sorted(int(k.split('_')[1]) for k in cells if k.split('_')[0] == str(f))
    cover = {
        'key': [Lib.P, Lib.E],
        'baseline_evidence': 'Research/DualKeyBreakthrough2400/E/{Domain.json,Closure.json,Verify.py}',
        'pivot': str(Lib.T),
        'first_domain': dom['first_domain'],
        'first_tail_first_h': dom['first_tail_first_h'],
        'historical_closed': dom['historical_closed'],
        'open_first': dom['open_first'],
        'fibers': {str(f): {'pivot': str(Lib.PIVOT[f]),
                            'H': hsets[f],
                            'D_bits': dom['fibers'][str(f)]['D_bits'],
                            'tail_first_h': dom['fibers'][str(f)]['tail_first_h']}
                   for f in (1, 2, 12, 18)},
        'cell_count': len(cells),
        'closed': [r['key'] for r in closed],
        'open': [r['key'] for r in resid],
        'claim': 'each cell is one complete counterexample prefix; '
                 'closed cell => that exact (f,h) prefix is impossible for N <= 10^2400',
    }
    assert len(closed) + len(resid) == 214
    (HERE / 'certs').mkdir(exist_ok=True)
    (HERE / 'certs/closed.json').write_text(json.dumps(closed, indent=0))
    (HERE / 'Residual.json').write_text(json.dumps(
        {'key': [Lib.P, Lib.E], 'cells': resid}, indent=0))
    (HERE / 'Coverage.json').write_text(json.dumps(cover, indent=0))

    print('cells=%d closed=%d residual=%d' % (len(cells), len(closed), len(resid)))
    print('closed:', [r['key'] for r in closed])
    for r in closed:
        print('  %-7s method=%-13s total_bits=%4d forest_bits=%4d euler_bits=%4d nodes=%d'
              % (r['key'], r['method'], r['total_bits'], r['forest_bits'],
                 r['euler_bits'], r['n_nodes']))
    op = sorted(resid, key=lambda r: r['total_bits'], reverse=True)
    print('top residual by total_bits:',
          [(r['key'], r['total_bits']) for r in op[:20]])
    print('B bit length', B.bit_length())


if __name__ == '__main__':
    main()
