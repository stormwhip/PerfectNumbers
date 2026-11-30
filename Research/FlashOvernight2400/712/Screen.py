"""Screen all remaining exact cells: growth with small factors only (fast), rank by remaining gap."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *
from Rank import cells as all_cells


def run_shard(k, n, head=64, steps=30, lim=0, out=None):
    cs = all_cells()
    mine = cs[k::n]
    Path(out).write_text('')
    with open(out, 'a') as f:
        for tag, h, P in mine:
            t0 = time.time()
            try:
                lb, ff, added, certs, hist, roots, leftovers = grow(f'{tag}|{h}', P, head=head, steps=steps,
                                                  ecpp_limit=lim, verbose=False)
                rec = dict(tag=tag, h=h, digits=digits(lb), base_digits=digits(state(P).base),
                           owners=len(ff.owners), certs=len(certs), win=lb > B,
                           hist=hist, secs=round(time.time() - t0, 1))
            except Exception as ex:
                rec = dict(tag=tag, h=h, error=type(ex).__name__ + ':' + str(ex)[:150],
                           secs=round(time.time() - t0, 1))
            f.write(json.dumps(rec) + '\n')
            f.flush()
            print(rec.get('tag'), rec.get('h'), rec.get('digits'), rec.get('error', ''), flush=True)


if __name__ == '__main__':
    assert __debug__
    k, n = int(sys.argv[1]), int(sys.argv[2])
    head = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    steps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    lim = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    out = sys.argv[6] if len(sys.argv) > 6 else str(HERE / 'logs' / f'screen_{k}.jsonl')
    run_shard(k, n, head, steps, lim, out)
