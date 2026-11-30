"""Witness of the Compose.Forest lower bound for a (19,46) q^6 cell."""
import sys
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'))
import Other46 as O


def details(f, g, head=32):
    st = O.C.State([(19, 46), (O.q, 6), (O.g0, f), (O.D, g)])
    vs, ee, ck = O.extras()
    rr, ed = O.graph(st, vs, ee, 1)
    fo = O.C.Forest(st, rr, ed, head, record=True)
    low, mark = fo.lower()
    print('cell', (f, g), 'bound digits', len(str(low)) - 1, 'roots', len(rr), 'edges', len(ed),
          'mark', mark)
    print('base digits', len(str(fo.base)) - 1)
    for z, h in sorted(fo.c.items(), key=lambda t: -len(str(t[0]))):
        choice = fo.log.get((z, h, 0))
        if choice:
            ex, C, kids, mk = choice
            print('root', len(str(z)), 'digits h', h, 'chosen f', ex,
                  'node digits', len(str(fo.node(z, h, 0))) - 1,
                  'kids', [(k, a) for k, a in kids], flush=True)


if __name__ == '__main__':
    for cell in [tuple(map(int, s.split(','))) for s in sys.argv[1:]]:
        details(*cell)
