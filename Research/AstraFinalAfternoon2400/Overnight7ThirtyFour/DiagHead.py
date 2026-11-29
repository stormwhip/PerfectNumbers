"""Dump the current optimal witness of a saved tree at a chosen head."""
import json
import sys
from pathlib import Path

sys.setrecursionlimit(300000)
R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
import FastGrow


def main(f, start, head):
    g = FastGrow.Grow(f, head=head, start=Path(start))
    v, mark = g.ff.lower()
    wit = list(g.ff.witness(mark))
    print('f', f, 'head', head, 'bound10', len(str(v)) - 1, 'witness', len(wit),
          'mark', mark, 'own', len(g.ff.owners), 'roots', g.roots, flush=True)
    for (z, ff, Cv) in wit:
        divs = FastGrow.divisors(z, ff)
        rows = []
        for q in divs:
            if q in g.s.rows:
                st = 'row'
            elif q in g.s.bad:
                st = 'bad'
            elif q in g.roots:
                st = 'root'
            elif g.s.D % q == 0:
                st = 'D'
            elif g.ff.owners.get(q) == z:
                st = 'kid'
            elif q in g.ff.owners:
                st = 'elsewhere'
            else:
                st = 'free'
            rows.append((q.bit_length(), st))
        print('emis z=%-22d bits %3d f %3d size10 %4d C10 %4d kids %3d divs %2d %s'
              % (z, z.bit_length(), ff, len(str(z ** ff)) - 1,
                 len(str(Cv)) - 1, len(g.ff.kids[z]), len(divs), rows[:8]),
              flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2],
         int(sys.argv[3]) if len(sys.argv) > 3 else 64)
