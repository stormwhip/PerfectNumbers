"""Second growth pass for the still-open (11,48) residual cells (longer rounds)."""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent
OPEN = [(12, 2), (12, 4), (12, 6), (12, 8), (12, 10), (12, 16), (16, 2), (16, 4)]


def work(item):
    sys.set_int_max_str_digits(0)
    sys.path.insert(0, str(H))
    import Grow48
    f, h = item
    try:
        v, roots, edges, added, closed = Grow48.grows(f, h, max_rounds=50, head=96,
                                                     use_big=True, factor_res=True, use_net=True)
        return dict(f=f, h=h, floor=len(str(v)) - 1, closed=closed,
                    roots=roots, owners=[[q, z] for q, z in edges], added=len(added), err=None)
    except Exception as e:
        import traceback
        return dict(f=f, h=h, floor=None, closed=False, err=f'{type(e).__name__}: {e}',
                    trace=traceback.format_exc()[-600:])


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    import multiprocessing as mp
    out = {}
    with mp.Pool(6) as pl:
        for r in pl.imap_unordered(work, OPEN):
            key = f"{r['f']}:{r['h']}"
            out[key] = r
            (H / 'growth48b.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
            print('DONE', key, 'floor', r['floor'], 'CLOSED' if r['closed'] else ('ERR ' + str(r['err'])), flush=True)
    print('SUMMARY', sum(1 for r in out.values() if r['closed']), 'of', len(out), flush=True)
