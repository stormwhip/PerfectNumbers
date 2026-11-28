"""Cross-check the two verifier recurrences against the reference implementations."""
import json
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
import Verify as V
from PivotCheck import C, B
from MaskedForest import exact_absence_bound as refB

T = 77192844961
HERE = Path(__file__).resolve().parent


def main(path, head):
    d = json.loads(Path(path).read_text())
    f = d['f']
    roots = [int(x) for x in d['roots']]
    owners = [(int(q), int(z)) for q, z in d['owners']]
    rows = ((7, 34), (T, f))
    a = V.forest_capacity(rows, roots, owners, head, (19,))
    b = V.forest_absence(rows, roots, owners, head, (19,))
    s = C.State(list(rows))
    ra = C.Forest(s, roots, owners, head).lower()[0]
    rb = refB(list(rows), roots, owners, head, (19,), B)
    print('f', f, 'head', head)
    print(' capacity  got10', len(str(a)) - 1, 'ref10', len(str(ra)) - 1,
          'MATCH', a == ra)
    print(' absence   got10', len(str(b)) - 1, 'ref10', len(str(rb)) - 1,
          'MATCH', b == rb)
    assert a == ra and b == rb


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 64)
