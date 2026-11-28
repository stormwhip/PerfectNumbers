"""Run all 21 residual (7,34) first fibers, transferring the best tree forward.

Discovery only.  For each fiber the shared ownership tree is transplanted,
grown against that fiber's exact compelled root set, then scored with both
sealed recurrences (C.Forest and exact_absence_bound).  The per-fiber certificate
forest is written under Work/certs/.
"""
import json
import sys
import time
from pathlib import Path

sys.setrecursionlimit(300000)

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
from MaskedForest import exact_absence_bound
import FastGrow

T = 77192844961
HERE = Path(__file__).resolve().parent
WORK = HERE / 'Work'
CERTS = WORK / 'certs'

FIBERS = [78, 72, 66, 60, 58, 52, 46, 42, 40, 36, 34, 30, 28, 24, 22, 18, 16,
          10, 6, 4, 1]


def score(f, roots, owners, head):
    s = C.State([(7, 34), (T, f)])
    a = C.Forest(s, roots, owners, head).lower()[0]
    b = exact_absence_bound([(7, 34), (T, f)], roots, owners, head, (19,), B)
    return a, b


def main():
    CERTS.mkdir(parents=True, exist_ok=True)
    results_path = WORK / 'results.json'
    results = json.loads(results_path.read_text()) if results_path.exists() else {}
    start = WORK / 'best_78.json'
    for f in FIBERS:
        if results.get(str(f)) and (CERTS / f'{f}.json').exists():
            cand = WORK / f'best_{f}.json'
            if cand.exists():
                start = cand
            print('skip completed fiber', f, 'seed', start, flush=True)
            continue
        print('=' * 70, flush=True)
        print('FIBER', f, 'start', start, flush=True)
        t0 = time.time()
        try:
            g = FastGrow.Grow(f, head=64, start=start)
            print('roots', g.roots, 'seed own', len(g.ff.owners),
                  'base10', len(str(g.s.X * g.s.D)) - 1, flush=True)
            v = g.run(rounds=250, target=10 ** 2401)
            print('grow done %.1fs best10 %d'
                  % (time.time() - t0, len(str(g.best_v)) - 1), flush=True)
            roots = g.roots
            owners = sorted(g.best_own.items())
            a, b = score(f, roots, owners, 64)
            ok = min(a, b) > B
            print('SCORE f %d C.Forest10 %d absence10 %d PASS %s'
                  % (f, len(str(a)) - 1, len(str(b)) - 1, ok), flush=True)
            cert = {'f': f, 'head': 64, 'roots': roots,
                    'owners': [[q, z] for q, z in owners],
                    'bound_C': len(str(a)) - 1,
                    'bound_absence': len(str(b)) - 1}
            (CERTS / f'{f}.json').write_text(
                json.dumps(cert, separators=(',', ':')))
            results[str(f)] = bool(ok)
            cand = WORK / f'best_{f}.json'
            cand.write_text(json.dumps({'f': f, 'head': 64, 'roots': roots,
                                        'owners': [[q, z] for q, z in owners]},
                                       separators=(',', ':')))
            if ok:
                start = cand
            print('seed updated to', start, flush=True)
        except Exception as exc:  # keep going; record the failure honestly
            import traceback
            traceback.print_exc()
            results[str(f)] = results.get(str(f), False)
            print('FIBER FAILED', f, exc, flush=True)
        results_path.write_text(json.dumps(results, indent=1))
    print('=' * 70, flush=True)
    print('RESULTS', results, flush=True)
    print('ALL PASS', all(results.get(str(f), False) for f in FIBERS),
          'remaining failed', [f for f in FIBERS if not results.get(str(f), False)],
          flush=True)


if __name__ == '__main__':
    main()
