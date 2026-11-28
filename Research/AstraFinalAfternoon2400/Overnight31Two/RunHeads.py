"""Discovery-only head sweep driver: repeatedly repair the best forest with growing head."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path[:0] = [str(HERE.parents[1] / 'AstraFinalAfternoon2400/ThirtyOne'),
                str(HERE.parents[1] / 'Session20261126')]
from PivotCheck import C  # noqa: E402
import Grow31


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('--heads', default='64,128,256,512,1024')
    ap.add_argument('--time', type=float, default=600, help='seconds per head')
    ap.add_argument('--roots', default='', help='comma separated root override')
    a = ap.parse_args()
    roots = [int(x) for x in a.roots.split(',')] if a.roots else Grow31.ROOTS[a.h]
    tag = a.roots.replace(',', '-') if a.roots else 'all'
    job = HERE / 'Work'
    job.mkdir(exist_ok=True)
    bestf = job / f'best_{a.h}_{tag}.json'
    B = 10 ** 2400
    for head in [int(x) for x in a.heads.split(',')]:
        g = Grow31.Grow(a.h, roots, head=head, maxtime=a.time,
                        start=str(bestf) if bestf.exists() else None)
        v = g.run(goal=B, same_limit=250)
        print('HEAD', head, 'h', a.h, 'best10', len(str(g.best_v)) - 1,
              'own', len(g.best_own), flush=True)
        if g.best_v > B:
            path = job / f'closed_{a.h}.json'
            path.write_text(json.dumps({'h': a.h, 'head': head, 'roots': g.roots,
                                        'owners': sorted(g.best_own.items()),
                                        'digits': len(str(g.best_v)) - 1}))
            print('CLOSED h', a.h, 'digits', len(str(g.best_v)) - 1, 'file', path, flush=True)
            return
        if g.best_v > 0:
            bestf.write_text(json.dumps({'h': a.h, 'head': head, 'roots': g.roots,
                                         'owners': sorted(g.best_own.items()),
                                         'digits': len(str(g.best_v)) - 1}))
    print('SWEEP DONE h', a.h, 'best10', len(str(g.best_v)) - 1, flush=True)


if __name__ == '__main__':
    main()
