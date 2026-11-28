import json
import gzip
import runpy
import sys
import time

Bm = runpy.run_path('OvernightAudit/audit_11x16_b.py')
St = Bm['St']
Forest = Bm['Forest']
exact_leaf = Bm['exact_leaf']
floor10 = Bm['floor10']

PACKET = 'Overnight7ThirtyFour/Sealed7x34v2.json.gz'
d = json.loads(gzip.decompress(open(PACKET, 'rb').read()))
EXPECTED = {34: 2477, 36: 2455, 40: 2411, 42: 2406, 46: 2473, 52: 2417,
            58: 2415, 60: 2402, 66: 2440, 72: 2551, 78: 2682}
B = 10 ** 2400
only = int(sys.argv[1]) if len(sys.argv) > 1 else None
for r in d['records']:
    f = r['f']
    if only and f != only:
        continue
    rows = tuple(tuple(x) for x in r['P'])
    tree = r['tree']
    roots = [int(z) for z in tree['roots']]
    owners = [(int(a), int(b)) for a, b in tree['owners']]
    head = int(tree['head'])
    t0 = time.time()
    s = St(rows)
    b1 = Forest(s, roots, owners, head).lower()
    b2 = exact_leaf(rows, roots, owners, head)
    got = floor10(min(b1, b2))
    print('f=%d roots=%d owners=%d head=%d floor A=%d B=%d got=%d expected=%d %s (%.1fs)'
          % (f, len(roots), len(owners), head, floor10(b1), floor10(b2), got,
             EXPECTED[f], 'OK' if got == EXPECTED[f] else 'MISMATCH',
             time.time() - t0))
