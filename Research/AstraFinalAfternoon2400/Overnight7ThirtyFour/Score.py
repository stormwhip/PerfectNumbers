"""Score a saved best ownership graph at any head, with both recurrences."""
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
from MaskedForest import exact_absence_bound
from FastForest import FastForest
import FastGrow

T = 77192844961
HERE = Path(__file__).resolve().parent


def main(path, heads):
    d = json.loads(Path(path).read_text())
    f = d['f']
    roots = d['roots']
    owners = [tuple(x) for x in d['owners']]
    s = C.State([(7, 34), (T, f)])
    for head in heads:
        t0 = time.time()
        F = C.Forest(s, roots, owners, head)
        a = F.lower()[0]
        t1 = time.time()
        ff = FastForest(s, roots, owners, head)
        bfast = ff.lower()[0]
        t2 = time.time()
        b = exact_absence_bound([(7, 34), (T, f)], roots, owners, head,
                                (19,), B)
        t3 = time.time()
        print('f %d head %4d  C.Forest10 %5d  fast10 %5d  absence10 %5d  '
              'BOTH>B %s  %.1fs/%.1fs/%.1fs'
              % (f, head, len(str(a)) - 1, len(str(bfast)) - 1,
                 len(str(b)) - 1, bool(min(a, b) > B), t1 - t0, t2 - t1, t3 - t2),
              flush=True)


if __name__ == '__main__':
    a = __import__('argparse').ArgumentParser()
    a.add_argument('path')
    a.add_argument('heads', nargs='+', type=int)
    args = a.parse_args()
    main(args.path, args.heads)
