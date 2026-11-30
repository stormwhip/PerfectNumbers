"""Run Compose.Forest on every exact (19,30) cell.

Roots = all certified prime divisors of the cell's exact D (h = v_p(D)), no
owner edges.  The frozen recurrence minimises over exact-exponent options and
one optional Euler position, so it supersedes the square-completion lemma and
adds the forced sigma residuals sigma(z^f)/gcd(.,base).

Additional kernel-prime gain K: if U (the unfactored cofactor of D after
complete trial division to R) is non-square, some prime r|U has odd v_r(D);
r > R.  If r cannot be the Euler prime, N >= base * r >= base * K.  This is
valid when fixed_euler holds or U % 4 == 3.

Writes Forest.json (full integers) and prints a compact summary.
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
cells = json.loads((HERE / 'Cells.json').read_text())


def kernel_gain(c):
    """K_eff for the unknown-prime parity gain of D's unfactored U."""
    U = int(c['U'])
    if U == 1 or c['U_square']:
        return 1
    if c['fixed_euler'] or U % 4 == 3:
        return Lib.next_prime_above(int(c['sieve']))
    return 1


def run(c, head):
    rows = [(int(z), int(e)) for z, e in c['rows']]
    st = C.State(rows)
    assert str(st.D) == c['D']
    roots = [int(p) for p, d in c['known']]
    for p in roots:
        assert st.D % p == 0, p
    fo = C.Forest(st, roots, {}, head)
    low, mark = fo.lower()
    return low, mark


out = {}
t0 = time.time()
closed = []
open_rows = []
for key in sorted(cells, key=lambda k: tuple(map(int, k.split('_')))):
    c = cells[key]
    low, mark = run(c, 32)
    Kg = kernel_gain(c)
    total = low * Kg
    old = int(c['bound'])
    best = max(total, old)
    rec = {'low': str(low), 'low_bits': low.bit_length(), 'K': str(Kg),
           'total': str(total), 'total_bits': total.bit_length(),
           'old_bits': old.bit_length(), 'best_bits': best.bit_length(),
           'closed': best > B, 'mark': mark,
           'nroots': len(c['known'])}
    out[key] = rec
    if best > B:
        closed.append(key)
    else:
        e = 0
        y = best
        while y <= B:
            y *= 2
            e += 1
        open_rows.append((e, key, rec['best_bits'], rec['nroots'],
                          c['fixed_euler'], c['U_mod4']))

(HERE / 'Forest.json').write_text(json.dumps(out, indent=0))
print('forest run %.1fs, cells=%d' % (time.time() - t0, len(out)), flush=True)
print('CLOSED by forest+kernel:', len(closed), flush=True)
print(closed, flush=True)
open_rows.sort()
print('remaining open:', len(open_rows), flush=True)
for e, key, bits, nr, fx, m4 in open_rows[:25]:
    print('  %-7s gapbits=%4d best=%4d nroots=%3d fixed=%d Umod4=%d'
          % (key, e, bits, nr, fx, m4), flush=True)
