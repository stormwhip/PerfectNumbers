"""Plan exact window audit for a new reserve denominator f.

Runs the frozen capacity audit (Research/DualKeyBreakthrough2400/Theory/Capacity.py,
read-only import) partitioned over processes, dumps every deferred (unresolved) window
with its exact integers, and reports the residual exact-test workload.

Usage: python -I -S -B -X int_max_str_digits=0 CapPlan.py <f> [workers] [cap]
Output: certs/Plan<f>.json  {f, workers, cap, queries, completed, tested, deferred:[...]}
"""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory'
sys.path.insert(0, str(FROZEN))
CAP = 300000
WORKERS = 16


def task(args):
    f, st, stride, cap = args
    import Capacity
    z = Capacity.audit(f, cap=cap, section=(st, stride))
    return z['queries'], z['completed'], z['tested'], z['deferred']


def main():
    assert __debug__
    f = int(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else WORKERS
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else CAP
    t0 = time.time()
    with Pool(n) as pool:
        parts = pool.map(task, [(f, i, n, cap) for i in range(n)])
    z = dict(f=f, workers=n, cap=cap,
             queries=sum(p[0] for p in parts),
             completed=sum(p[1] for p in parts),
             tested=sum(p[2] for p in parts),
             deferred=[x for p in parts for x in p[3]])
    out = HERE / 'certs' / f'Plan{f}.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(z, separators=(',', ':')) + '\n', encoding='utf8')
    wh = sum(min(x[-2:]) - cap for x in z['deferred'])
    print(json.dumps(dict(f=f, workers=n, cap=cap, queries=z['queries'],
                          completed=z['completed'], tested=z['tested'],
                          deferred=len(z['deferred']), residual_divisions=wh,
                          max_side=max([min(x[-2:]) for x in z['deferred']], default=0),
                          seconds=round(time.time() - t0, 1))), flush=True)
    print('plan written', out, flush=True)


if __name__ == '__main__':
    main()
