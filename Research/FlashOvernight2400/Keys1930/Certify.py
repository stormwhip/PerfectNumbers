"""Build the (19,30) certificate set (v2, includes targeted-root runs).

Inputs (produced in this directory):
  Cells.json   exact rebuilt 214 cells with D, base, certified factorisation to 1e7
  Growth.json  per-cell witness-driven forest graphs (plain growth)
  Target.json  targeted structural-ECM runs: new roots from U / C_12 / C_18 /
               Phi_d(q_f) pieces plus deeper growth graphs

Outputs:
  certs/closed.json  every cell whose exact integer lower bound is > 10^2400
  Residual.json      the remaining exact cells with their best known lower bound
  Coverage.json      first-pivot domain, open fibres, second-pivot exact sets

For every closed cell the certificate is:
  * rows => exact State (Compose.State), exact D and base;
  * roots = certified primes (< 2^64, deterministic MR) dividing D;
  * owners = child->parent edges (all primes < 2^64) for Compose.Forest;
  * head, and the exact integer Forest.lower() bound.
Closed cells in this run close on the forest bound alone (no U/kernel assumption).
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C
import PrimeCheck as pc

B = Lib.B
HEAD_GROWTH = 32
HEAD_TARGET = 48


def forest_low(st, roots, owners, head):
    low, mark = C.Forest(st, roots, owners, head).lower()
    return low


def valid_graph(st, roots, owners):
    V = set(roots) | set(owners)
    for p in V:
        if not (p < 2**64 and pc.prime64(p)):
            return False
    for p in roots:
        if st.D % p:
            return False
    for q in owners:
        if st.D % q == 0:
            return False
    try:
        C.validate_forest(st, roots, [[q, z] for q, z in owners.items()], 32,
                          lambda q: q < 2**64 and pc.prime64(q))
    except ValueError:
        return False
    return True


def main():
    cells = json.loads((HERE / 'Cells.json').read_text())
    growth = json.loads((HERE / 'Growth.json').read_text())
    target = {}
    tp = HERE / 'Target.json'
    if tp.exists():
        target = json.loads(tp.read_text())
    growth2 = {}
    gp = HERE / 'Growth2.json'
    if gp.exists():
        growth2 = json.loads(gp.read_text())

    # shared fibre factors found in any Target run (C_12 / C_18 factors)
    shared = {12: set(), 18: set()}
    for rec in target.values():
        for fstr, ps in rec.get('cf_found', {}).items():
            f = int(fstr)
            if f in shared:
                shared[f].update(int(p) for p in ps)
    sp = HERE / 'SharedEcm.json'
    if sp.exists():
        for fstr, d in json.loads(sp.read_text()).items():
            f = int(fstr)
            if f in shared:
                shared[f].update(int(p) for p in d)

    closed = []
    resid = []
    for key in sorted(cells, key=lambda k: tuple(map(int, k.split('_')))):
        c = cells[key]
        f = int(c['f'])
        rows = [(int(z), int(e)) for z, e in c['rows']]
        st = C.State(rows)
        assert str(st.D) == c['D'] and str(st.base) == c['base']
        known = [int(p) for p, d in c['known']]
        for p in known:
            assert st.D % p == 0

        # ---- candidate forest graphs ----
        cands = []   # (low, roots, owners, head)
        # (0) plain roots only
        r0 = list(known)
        cands.append((forest_low(st, r0, {}, HEAD_GROWTH), r0, {}, HEAD_GROWTH))
        # (1) plain growth graph with augmented roots
        g = growth.get(key)
        owners1 = {int(q): int(z) for q, z in g['owners']} if g else {}
        r1 = list(known)
        for p in sorted(shared.get(f, ())):
            if st.D % p == 0 and p not in r1:
                r1.append(p)
        cands.append((forest_low(st, r1, owners1, HEAD_GROWTH), r1, owners1, HEAD_GROWTH))
        # (2) targeted graph (roots may include new ECM primes; deeper growth)
        t = target.get(key)
        if t:
            r2 = sorted(set(int(p) for p in t['roots']))
            owners2 = {int(q): int(z) for q, z in t['owners']}
            if valid_graph(st, r2, owners2):
                cands.append((forest_low(st, r2, owners2, HEAD_TARGET), r2,
                              owners2, HEAD_TARGET))
        # (3) second growth pass with shared C_f roots
        g2 = growth2.get(key)
        if g2:
            r3 = sorted(set(int(p) for p in g2['roots']))
            owners3 = {int(q): int(z) for q, z in g2['owners']}
            if valid_graph(st, r3, owners3):
                cands.append((forest_low(st, r3, owners3, HEAD_GROWTH), r3,
                              owners3, HEAD_GROWTH))

        low, roots, owners, head = max(cands, key=lambda t: t[0])
        edges = [[q, z] for q, z in owners.items()]
        V = set(roots) | set(owners)
        for q in V:
            assert q < 2**64 and pc.prime64(q)
        for q in roots:
            assert st.D % q == 0
        for q in owners:
            assert st.D % q != 0
        C.validate_forest(st, roots, edges, head, lambda q: q < 2**64 and pc.prime64(q))

        U = int(c['U'])
        fixed = st.fixed_euler
        K = (Lib.next_prime_above(int(c['sieve']))
             if (U != 1 and not c['U_square'] and (fixed or U % 4 == 3)) else 1)
        eul = int(c['bound'])
        # closed determination: forest bound alone, or the independent
        # Euler-branch square-completion bound.  The U-kernel product low*K is
        # NOT used to claim a closure: when a cell has roots that were extracted
        # from U, the kernel-prime argument could double count that root.
        if low > B:
            method, total = 'forest', low
        elif eul > B:
            method, total = 'euler', eul
        else:
            method, total = (('forest', low) if low >= eul else ('euler', eul))
        rec = {
            'key': key, 'f': f, 'h': int(c['h']),
            'rows': c['rows'], 'D': c['D'], 'D_bits': int(c['D_bits']),
            'base': c['base'], 'base_bits': int(c['base_bits']),
            'roots': roots, 'owners': edges, 'head': head,
            'n_nodes': len(V), 'forest_bound': str(low),
            'forest_bits': low.bit_length(),
            'euler_bound': str(eul), 'euler_bits': eul.bit_length(),
            'kernel_prime': str(K), 'total': str(total),
            'total_bits': total.bit_length(), 'method': method,
            'fixed_euler': bool(fixed),
            'U': c['U'], 'U_bits': int(c['U_bits']),
            'U_mod4': int(c['U_mod4']), 'U_square': bool(c['U_square']),
            'sieve': int(c['sieve']),
        }
        if total > B:
            closed.append(rec)
        else:
            resid.append(rec)

    hsets = {}
    for f in (1, 2, 12, 18):
        hsets[f] = sorted(int(k.split('_')[1]) for k in cells if k.split('_')[0] == str(f))
    dom = json.loads((Lib.R / 'DualKeyBreakthrough2400/E/Domain.json').read_text())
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
        print('  %-7s method=%-13s total_bits=%4d forest_bits=%4d euler_bits=%4d '
              'roots=%3d nodes=%d head=%d'
              % (r['key'], r['method'], r['total_bits'], r['forest_bits'],
                 r['euler_bits'], len(r['roots']), r['n_nodes'], r['head']))
    op = sorted(resid, key=lambda r: r['total_bits'], reverse=True)
    print('top residual by total_bits:',
          [(r['key'], r['total_bits']) for r in op[:16]])
    print('B bit length', B.bit_length())


if __name__ == '__main__':
    main()
