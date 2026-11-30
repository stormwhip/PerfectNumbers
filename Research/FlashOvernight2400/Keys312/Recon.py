"""Recon: reproduce/extend stored (31,2) forests with the frozen Compose recurrence.

Read-only on frozen files.  Prints (h, head, floor) triples.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
RES = HERE.parents[1]
sys.path.insert(0, str(RES / 'Nov25' / 'Compose'))
sys.path.insert(0, str(RES / 'Session20261126'))
import Compose as C
from PivotCheck import exact_leaf

W = RES / 'AstraFinalAfternoon2400' / 'Overnight31Two' / 'Work'
B = 10 ** 2400


def floor10(n):
    return len(str(n)) - 1


def main():
    heads = [int(x) for x in sys.argv[1:]] or [1024]
    rows = []
    for fp in sorted(W.glob('Best*.json')):
        d = json.loads(fp.read_bytes())
        h = d['h']
        roots = [int(q) for q in d['roots']]
        owners = [tuple(int(y) for y in e) for e in d['owners']]
        rec = d['head']
        s = C.State([(31, 2), (331, h)])
        for head in heads + [rec]:
            t = time.time()
            try:
                lo = C.Forest(s, roots, {q: z for q, z in owners}, head).lower()[0]
                fl = floor10(lo)
            except Exception as e:
                fl = None
                print('ERR', fp.name, head, type(e).__name__, e, flush=True)
            rows.append((fp.name, h, len(roots), len(owners), head, fl, round(time.time() - t, 1)))
            print(rows[-1], flush=True)
    return rows


if __name__ == '__main__':
    assert __debug__
    main()
