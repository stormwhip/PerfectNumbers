"""Status of the 157-cell (19,46) q^6 fibre with the frozen Conserved2400 forest."""
import sys, time, json
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'))
import Other46 as O

if __name__ == '__main__':
    out = {}
    t0 = time.time()
    for cell in O.dom46():
        t = time.time()
        out['%d,%d' % cell] = O.ordinary(*cell)
        if out['%d,%d' % cell][0] != 'open':
            print(cell, out['%d,%d' % cell], round(time.time() - t, 2), flush=True)
    (HERE / 'Status.json').write_text(json.dumps(out))
    op = [k for k, v in out.items() if v[0] == 'open']
    print('closed', len(out) - len(op), 'open', len(op), 'seconds', round(time.time() - t0), flush=True)
    print('margins', sorted((v[1], k) for k, v in out.items() if v[0] == 'open'), flush=True)
