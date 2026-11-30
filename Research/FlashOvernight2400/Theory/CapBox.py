"""Box-assisted capacity audit for a new reserve denominator f.

Uses the frozen affine-box tool inside the frozen Capacity audit (read-only imports).
Outputs a plan file with any windows still deferred after the analytic box pass.

Usage: python ... CapBox.py <f> [workers] [cap]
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
    z = Capacity.audit(f, cap=cap, box_mode=True, section=(st, stride))
    return (z['queries'], z['completed'], z['tested'], z['deferred'],
            z['affine_boxes,trials,empty'])


def main():
    assert __debug__
    f = int(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 300000
    t0 = time.time()
    with Pool(n) as pool:
        parts = pool.map(task, [(f, i, n, cap) for i in range(n)])
    z = dict(f=f, workers=n, cap=cap, mode='box',
             queries=sum(p[0] for p in parts),
             completed=sum(p[1] for p in parts),
             tested=sum(p[2] for p in parts),
             deferred=[x for p in parts for x in p[3]],
             aff_boxes=sum(p[4][0] for p in parts),
             aff_trials=sum(p[4][1] for p in parts),
             aff_empty=sum(p[4][2] for p in parts))
    out = HERE / 'certs' / f'Plan{f}box.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(z, separators=(',', ':')) + '\n', encoding='utf8')
    wh = sum(min(x[-2:]) - cap for x in z['deferred'])
    print(json.dumps(dict(f=f, mode='box', workers=n, cap=cap, queries=z['queries'],
                          completed=z['completed'], tested=z['tested'],
                          aff_boxes=z['aff_boxes'], aff_empty=z['aff_empty'],
                          deferred=len(z['deferred']), residual_divisions=wh,
                          max_side=max([min(x[-2:]) for x in z['deferred']], default=0),
                          seconds=round(time.time() - t0, 1))), flush=True)
    print('plan written', out, flush=True)


if __name__ == '__main__':
    main()
