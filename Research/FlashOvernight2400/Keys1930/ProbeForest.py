"""Probe Compose.Forest lower bounds on individual exact (19,30) cells.

Roots: every certified prime divisor of the cell's exact D, with
h = v_p(D).  No owner edges (plain forest).  The frozen Forest recurrence
already computes the minimum over exact-exponent options and over one
optional Euler position, so it subsumes the square-completion lemma and adds
the forced sigma residuals sigma(z^f)/gcd(.,base).
"""
from pathlib import Path
import json
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C

B = Lib.B
cells = json.loads((HERE / 'Cells.json').read_text())


def forest_bound(c, head=16):
    rows = [(int(z), int(e)) for z, e in c['rows']]
    st = C.State(rows)
    assert str(st.D) == c['D']
    known = [(int(p), int(d)) for p, d in c['known']]
    assert st.fixed_euler == bool(c['fixed_euler'])
    roots = [p for p, d in known]
    owners = {}
    # every root must be compelled by D
    for p in roots:
        assert st.D % p == 0, p
    t0 = time.time()
    fo = C.Forest(st, roots, owners, head)
    low, mark = fo.lower()
    return low, mark, time.time() - t0


for key in ('18_101', '12_138', '18_102', '12_136', '12_134', '18_98',
            '18_97', '1_102', '18_100'):
    c = cells[key]
    low, mark, dt = forest_bound(c, head=16)
    old = int(c['bound'])
    print('%s base=%d D=%d nroots=%d head=16  forest_bits=%d  old_bits=%d  gain=%d  closed=%s  %.2fs'
          % (key, c['base_bits'], c['D_bits'], len(c['known']), low.bit_length(),
             old.bit_length(), low.bit_length() - old.bit_length(), low > B, dt),
          flush=True)
