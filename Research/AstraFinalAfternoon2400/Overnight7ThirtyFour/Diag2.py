"""Diagnose why FastGrow stalls: status of every witness emission's divisors."""
from math import gcd
import json
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
from FastForest import FastForest, sigma, sigma_odd, valuation
import FastGrow

T = 77192844961


def main(f=78, head=16, rounds=6):
    g = FastGrow.Grow(f, head, verbose=True)
    print('roots', g.roots, 'own', len(g.own), flush=True)
    for _ in range(rounds):
        v, added, moved, nwit = g.step()
        print('round bound10', len(str(v)) - 1, 'added', added, 'moved', moved,
              'wit', nwit, flush=True)
        if added == 0 and moved == 0:
            break
    v, mark = g.ff.lower()
    wit = list(g.ff.witness(mark))
    print('== final bound10', len(str(v)) - 1, 'witness', len(wit), flush=True)
    for (z, ff, Cv) in wit:
        S = sigma_odd(z, ff)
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
        print('emis z %d f %d  size10 %d C10 %d  kids %d  divs %d %s'
              % (z.bit_length(), ff, len(str(z ** ff)) - 1,
                 len(str(Cv)) - 1 if Cv else 0, len(g.ff.kids[z]), len(divs),
                 rows[:12]), flush=True)
        print('   value10', len(str(g.ff.node(z, mark and 0 or 0, 0))) - 1 if z == mark else '', flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 78,
         int(sys.argv[2]) if len(sys.argv) > 2 else 16)
