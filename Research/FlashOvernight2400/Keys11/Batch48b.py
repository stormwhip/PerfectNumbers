"""Batch: merged-pool 3-row FastForest bound for every residual (11,48) cell f=12,16."""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent
REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}


def work(item):
    sys.set_int_max_str_digits(0)
    sys.path.insert(0, str(H))
    import Cell48
    f, h = item
    try:
        v, mark, ff, info = Cell48.evaluate([(11, 48), (Cell48.T, f), (Cell48.K[f], h)], head=96)
        return (f, h, len(str(v)) - 1, v > 10 ** 2400, len(info[1]), len(info[2]), None)
    except Exception as e:
        return (f, h, None, False, 0, 0, f'{type(e).__name__}: {e}')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    import multiprocessing as mp
    out = {}
    items = [(f, h) for f in (12, 16) for h in REM[f]]
    with mp.Pool(6) as pool:
        for f, h, fl, ok, nr, ne, err in pool.imap_unordered(work, items):
            out[f'{f}:{h}'] = dict(floor=fl, closed=ok, roots=nr, edges=ne, err=err, pool='merge')
            (H / 'assess48d.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
            print(f, h, fl, 'CLOSED' if ok else (err or 'open'), flush=True)
    print('SUMMARY', sum(1 for v in out.values() if v['closed']), 'of', len(out), flush=True)
