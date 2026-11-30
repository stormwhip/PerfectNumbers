"""Crossing-mode capacity audit for a new reserve denominator f.

Uses the frozen Euclidean-quotient-line tool inside the frozen Capacity audit
(read-only imports).  Independent-second-algorithm companion of CapBox.py.

Usage: python ... CapCross.py <f> [workers] [cap]
"""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory'
sys.path.insert(0, str(FROZEN))


def task(args):
    f, st, stride, cap = args
    import Capacity
    z = Capacity.audit(f, cap=cap, cross_mode=True, section=(st, stride))
    return (z['queries'], z['completed'], z['tested'], z['deferred'],
            z['empty_boxes,linear_forms,_'])


def main():
    assert __debug__
    f = int(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 300000
    t0 = time.time()
    with Pool(n) as pool:
        parts = pool.map(task, [(f, i, n, cap) for i in range(n)])
    z = dict(f=f, workers=n, cap=cap, mode='cross',
             queries=sum(p[0] for p in parts),
             completed=sum(p[1] for p in parts),
             tested=sum(p[2] for p in parts),
             deferred=[x for p in parts for x in p[3]],
             empty_boxes=sum(p[4][0] for p in parts),
             linear_forms=sum(p[4][1] for p in parts))
    out = HERE / 'certs' / f'Plan{f}cross.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(z, separators=(',', ':')) + '\n', encoding='utf8')
    print(json.dumps(dict(f=f, mode='cross', workers=n, cap=cap, queries=z['queries'],
                          completed=z['completed'], tested=z['tested'],
                          empty_boxes=z['empty_boxes'], linear_forms=z['linear_forms'],
                          deferred=len(z['deferred']),
                          seconds=round(time.time() - t0, 1))), flush=True)
    print('plan written', out, flush=True)


if __name__ == '__main__':
    main()
