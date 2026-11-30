"""Batch: 3-row re-rooted F10 graft bound for every residual (11,48) cell f=12,16."""
import sys, json, os
from pathlib import Path
H = Path(__file__).resolve().parent
B_DIR = H.parents[1] / 'DualKeyBreakthrough2400/B'
REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}


def work(item):
    sys.set_int_max_str_digits(0)
    sys.path.insert(0, str(B_DIR))
    from Leaves1148 import leaf
    f, h = item
    try:
        b, w, info = leaf(f, h, src='F10')
        return (f, h, len(str(b)) - 1, b > 10 ** 2400, len(info[1]), len(info[2]), None)
    except Exception as e:
        return (f, h, None, False, 0, 0, f'{type(e).__name__}: {e}')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    import multiprocessing as mp
    items = [(f, h) for f in (12, 16) for h in REM[f]]
    out = {}
    with mp.Pool(6) as pool:
        for f, h, fl, ok, nr, ne, err in pool.imap_unordered(work, items):
            out[f'{f}:{h}'] = dict(floor=fl, closed=ok, roots=nr, edges=ne, err=err)
            print(f, h, 'floor', fl, 'CLOSED' if ok else ('ERR ' + str(err) if err else 'open'),
                  'roots', nr, 'edges', ne, flush=True)
            (H / 'assess48c.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
    ncl = sum(1 for v in out.values() if v['closed'])
    print('SUMMARY closed', ncl, 'of', len(out), flush=True)
