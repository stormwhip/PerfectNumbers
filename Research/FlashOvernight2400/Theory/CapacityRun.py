"""Parallel extension of the fractional-reserve capacity audit to a new denominator f.

Reuses the frozen pricing/forcing kernel at Research/DualKeyBreakthrough2400/Theory/Capacity.py
(read-only) but partitions the exact window list over processes and records the merged
certificate in Research/FlashOvernight2400/Theory/certs/Capacity<f>.json.

Usage:  python -I -S -B -X int_max_str_digits=0 CapacityRun.py <f> [workers]
Nothing is written unless --record is given, in which case the merged certificate is
written and the script exits nonzero if any window was deferred (unresolved).
"""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory'
sys.path.insert(0, str(FROZEN))
CAP = 300000


def task(args):
    f, st, stride = args
    import Capacity
    z = Capacity.audit(f, cap=CAP, section=(st, stride))
    return (z['queries'], z['completed'], z['tested'], z['deferred'])


def main():
    assert __debug__
    f = int(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 32
    t0 = time.time()
    with Pool(n) as pool:
        parts = pool.map(task, [(f, i, n) for i in range(n)])
    merged = dict(f=f, workers=n, cap=CAP,
                  queries=sum(p[0] for p in parts),
                  completed=sum(p[1] for p in parts),
                  tested=sum(p[2] for p in parts),
                  deferred=[x for p in parts for x in p[3]])
    print(json.dumps({k: (len(v) if k == 'deferred' else v) for k, v in merged.items()}),
          'seconds', round(time.time() - t0, 1), flush=True)
    out = HERE / 'certs' / f'Capacity{f}.json'
    out.parent.mkdir(exist_ok=True)
    if '--record' in sys.argv:
        assert not merged['deferred'], 'unresolved windows: cannot record reserve'
        out.write_text(json.dumps(merged, indent=1) + '\n', encoding='utf8')
        print('recorded', out, flush=True)


if __name__ == '__main__':
    main()
