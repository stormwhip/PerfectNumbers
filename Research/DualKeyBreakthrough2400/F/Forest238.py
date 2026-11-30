"""Unconditional forest bounds for ALL 238 raw (v_A6,v_D) pairs of the (19,46)
q^6 fibre, including the 81 pairs excluded only in the alpha>=5 Euler stratum by
the weighted price.  Compose.Forest is a pure lower bound and its optional-Euler
variant covers the linear (alpha=1) Euler position, so closures here are
unconditional."""
import sys, json, time
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'))
import Other46 as O

if __name__ == '__main__':
    out = {}
    t0 = time.time()
    for f in range(2, 29, 2):
        for g in range(2, 35, 2):
            k, d = O.ordinary(f, g)
            out['%d,%d' % (f, g)] = [k, d]
        print('f', f, round(time.time() - t0), flush=True)
    (HERE / 'Forest238.json').write_text(json.dumps(out))
    closed = sum(1 for v in out.values() if v[0] == 'closed')
    print('closed', closed, 'open', len(out) - closed, 'seconds', round(time.time() - t0))
