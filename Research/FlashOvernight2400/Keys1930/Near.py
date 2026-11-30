"""Compact per-cell details for the near-threshold open cells of (19,30)."""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
from math import prod

B = Lib.B
cells = json.loads((HERE / 'Cells.json').read_text())
rows = []
for k, c in cells.items():
    if c['closed']:
        continue
    bound = int(c['bound'])
    gap = 0
    x = B
    # smallest e with bound*2^e > B
    e = 0
    y = bound
    while y <= B:
        y *= 2
        e += 1
    rows.append((e, c))
rows.sort(key=lambda r: r[0])
print('open', len(rows))
for e, c in rows[:24]:
    known = [(int(p), int(d)) for p, d in c['known']]
    odd = [p for p, d in known if d % 2]
    even1 = [p for p, d in known if d % 2 == 0]
    print('f=%-2d h=%-4d gapbits=%3d base=%4d D=%4d U=%4d Umod4=%d Usq=%s fixed=%d nodd=%3d maxodd=%s maxeven1mod4=%s'
          % (c['f'], c['h'], e, c['base_bits'], c['D_bits'], c['U_bits'],
             c['U_mod4'], c['U_square'], c['fixed_euler'], len(odd),
             max(odd) if odd else 0,
             max([p for p in even1 if p % 4 == 1], default=0)))
