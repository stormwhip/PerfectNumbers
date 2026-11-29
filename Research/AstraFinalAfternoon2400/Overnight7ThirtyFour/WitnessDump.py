"""Witness dump on the best discovered forest for a residual first (discovery)."""
from math import gcd, prod
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
import FastForest
import FastGrow


def main(f, head=16, rounds=120):
    g = FastGrow.Grow(f, head, verbose=False)
    g.run(rounds)
    ff = FastForest.FastForest(g.s, g.roots, sorted(g.best_own.items()), head,
                              record=True)
    v, mark = ff.lower()
    print('f', f, 'bound10', len(str(v)) - 1, 'base10', len(str(ff.base)) - 1,
          'mark', mark, flush=True)
    for z, h in ff.c.items():
        print('root', z, 'node0_10', len(str(ff.node(z, h, 0))) - 1,
              'node1_10', len(str(ff.node(z, h, 1))) - 1, flush=True)
    wit = list(ff.witness(mark))
    print('witness nodes', len(wit), flush=True)
    for (z, f, Cv) in wit:
        print('  z %-22d bits %3d f %3d C10 %4d kids %d' %
              (z, z.bit_length(), f,
               len(str(Cv)) - 1 if Cv else 0, len(ff.kids[z])), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 78,
         int(sys.argv[2]) if len(sys.argv) > 2 else 16)
