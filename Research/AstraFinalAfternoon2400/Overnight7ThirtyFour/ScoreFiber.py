"""Reproduce/score one fiber after growth, with diagnostics."""
import json
import sys
import time
import traceback
from pathlib import Path

sys.setrecursionlimit(300000)
R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
from MaskedForest import exact_absence_bound
import FastGrow

T = 77192844961


def main(f, start, rounds=250, goal=2401, head=64):
    g = FastGrow.Grow(f, head=head, start=Path(start))
    print('roots', g.roots, 'own', len(g.ff.owners), 'head', head, flush=True)
    v = g.run(rounds=rounds, target=10 ** goal)
    print('grow best10', len(str(g.best_v)) - 1, flush=True)
    roots = g.roots
    owners = sorted(g.best_own.items())
    s = C.State([(7, 34), (T, f)])
    try:
        t = time.time()
        a = C.Forest(s, roots, owners, head).lower()[0]
        print('C.Forest10', len(str(a)) - 1, '%.1fs' % (time.time() - t),
              flush=True)
        t = time.time()
        b = exact_absence_bound([(7, 34), (T, f)], roots, owners, head, (19,), B)
        print('absence10', len(str(b)) - 1, '%.1fs' % (time.time() - t),
              flush=True)
        ok = min(a, b) > B
        print('PASS', ok, flush=True)
        if ok:
            cert = {'f': f, 'head': head, 'roots': roots,
                    'owners': [[q, z] for q, z in owners],
                    'bound_C': len(str(a)) - 1,
                    'bound_absence': len(str(b)) - 1}
            out = Path(__file__).resolve().parent / 'Work' / 'certs' / f'{f}.json'
            out.write_text(json.dumps(cert, separators=(',', ':')))
            best = Path(__file__).resolve().parent / 'Work' / f'best_{f}.json'
            best.write_text(json.dumps({'f': f, 'head': head, 'roots': roots,
                                        'owners': [[q, z] for q, z in owners]},
                                       separators=(',', ':')))
            print('saved cert and best', flush=True)
    except Exception:
        traceback.print_exc()
        raise


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2],
         int(sys.argv[3]) if len(sys.argv) > 3 else 250,
         2401,
         int(sys.argv[4]) if len(sys.argv) > 4 else 64)
