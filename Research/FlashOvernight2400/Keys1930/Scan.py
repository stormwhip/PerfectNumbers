"""Rebuild the 214 exact (19,30) cells, re-derive every D exactly, strip the
complete certified factorization by deterministic trial division to 10^7, and
compute the Euler-branch square-completion lower bound for each cell.

Writes Keys1930/Cells.json (full integers; not for LLM reading) and prints a
compact summary.  No item is claimed closed here unless bound > 10^2400 exactly.
"""
from pathlib import Path
import json
import sys
import time
from math import prod

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C

B = Lib.B
T, P, E = Lib.T, Lib.P, Lib.E
R1, R2 = 10**6, 10**7

t0 = time.time()
cells = Lib.all_cells()
counts = {f: len(cells[f][0]) for f in cells}
print('rebuilt cells', counts, 'total', sum(counts.values()), flush=True)
assert counts == {1: 53, 2: 11, 12: 70, 18: 80}
for f in (1, 2, 12, 18):
    assert cells[f][1] == {1: 215, 2: 31, 12: 283, 18: 213}[f]

# cross-check against frozen E/Domain.json
edom = json.loads((Lib.R / 'DualKeyBreakthrough2400/E/Domain.json').read_text())
for f in (1, 2, 12, 18):
    rec = edom['fibers'][str(f)]
    assert sorted(cells[f][0]) == rec['H'], f
    byh = {int(c['h']): c for c in rec['cells']}
    for h, st in cells[f][0].items():
        assert byh[h]['Dnew'] == str(st.D)
        assert byh[h]['rows'] == [[str(z), e] for z, e in st.rows.items()]
print('cross-check E/Domain.json: all 214 cells identical', flush=True)

pr7 = Lib.prime_list(R2)
pr6set = None
print('primes <= 1e7:', len(pr7), flush=True)

out = {}
summary = []
for f in (1, 2, 12, 18):
    pf = dict(Lib.PFAC[f])
    for h, st in sorted(cells[f][0].items()):
        D = st.D
        base = st.base
        known, n = Lib.cell_data(f, h, st)
        k2, U = Lib.trial_strip(n, pr7)
        for p, d in k2.items():
            known[p] = known.get(p, 0) + d
        # exact identity check
        assert prod(p**d for p, d in known.items()) * U == D
        fixed = st.fixed_euler
        b7, cases7 = Lib.euler_bound(base, known, U, fixed, R2)
        # E-group style bound (sieve 1e6) for cross-check
        known6 = {p: d for p, d in known.items() if (p <= R1 or p in pf)}
        U6 = D // prod(p**d for p, d in known6.items())
        bE6 = Lib.bound_E_style(base, known6, U6, fixed, R1)
        out['%d_%d' % (f, h)] = {
            'f': f, 'h': h, 'rows': [[str(z), e] for z, e in st.rows.items()],
            'fixed_euler': fixed,
            'D': str(D), 'D_bits': D.bit_length(),
            'base': str(base), 'base_bits': base.bit_length(),
            'known': [[int(p), int(d)] for p, d in sorted(known.items())],
            'U': str(U), 'U_bits': U.bit_length(), 'U_mod4': U % 4,
            'U_square': U == 1 or Lib.isqrt(U) ** 2 == U,
            'sieve': R2,
            'bound': str(b7), 'bound_bits': b7.bit_length(),
            'cases': {k: str(v) for k, v in cases7.items()},
            'closed': b7 > B,
            'bound_E6': str(bE6), 'bound_E6_bits': bE6.bit_length(),
        }
        summary.append((f, h, base.bit_length(), b7.bit_length(),
                        (bE6 > B), (b7 > B)))

(HERE / 'Cells.json').write_text(json.dumps(out, indent=0))
print('wrote Cells.json (%.1fs)' % (time.time() - t0), flush=True)

# summary
for f in (1, 2, 12, 18):
    rows = [s for s in summary if s[0] == f]
    closed = [s for s in rows if s[5]]
    print('f=%-2d cells=%3d closed=%3d  gap_bits open: min=%s max=%s'
          % (f, len(rows), len(closed),
             min([7997 - s[3] for s in rows if not s[5]] or [0]),
             max([7997 - s[3] for s in rows if not s[5]] or [0])), flush=True)
allc = [s for s in summary if s[5]]
print('TOTAL closed by Euler-branch + 1e7 sieve:', len(allc), flush=True)
print('closed list:', [(s[0], s[1]) for s in allc], flush=True)
op = sorted([s for s in summary if not s[5]], key=lambda s: s[3], reverse=True)
print('top open by bound_bits:', [(s[0], s[1], s[3]) for s in op[:16]], flush=True)
print('B bit length', B.bit_length(), '| 10^2400 exact compare used', flush=True)
