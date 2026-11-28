"""Root node-value report for one fiber seeded from a saved tree (discovery)."""
import json
import sys
from pathlib import Path

sys.setrecursionlimit(300000)
R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
import FastForest
import FastGrow

T = 77192844961


def main(f, start, head=64):
    g = FastGrow.Grow(f, head=head, start=Path(start))
    v, mark = g.ff.lower()
    print('f', f, 'roots', g.roots, 'own', len(g.ff.owners),
          'bound10', len(str(v)) - 1, 'base10', len(str(g.ff.base)) - 1,
          'mark', mark, flush=True)
    for z, h in g.ff.c.items():
        n0 = g.ff.node(z, h, 0)
        n1 = g.ff.node(z, h, 1)
        print(' root %-22d node0_10 %4d node1_10 %4d loss %3d'
              % (z, len(str(n0)) - 1, len(str(n1)) - 1,
                 len(str(n0)) - len(str(n1))), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2])
