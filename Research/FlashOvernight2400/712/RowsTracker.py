"""Maintain Rows.json: the 59 frozen (7,12) parent rows with their exact remaining cell lists."""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
NB = R / 'DualKeyBreakthrough2400/A/Next712'
old = json.loads((NB / 'Residual.json').read_bytes())
new = json.loads((HERE / 'Residual2.json').read_bytes())

rows = {}
ncell_closed = 0
for tag, v in old['remaining'].items():
    if v is None:
        closed = tag not in new['remaining']
        rows[tag] = dict(type='row', domain=1, status='CLOSED' if closed else 'OPEN',
                         remaining=[] if closed else [None], closed_cells=[] if not closed else [None])
        ncell_closed += 1 if closed else 0
    else:
        dom = list(v['exponents'])
        out = new['remaining'].get(tag)
        rem = [] if out is None else list(out['exponents'])
        closed = [h for h in dom if h not in rem]
        rows[tag] = dict(type='pivot', pivot=v['pivot'], domain=len(dom),
                         closed_cells=sorted(closed), remaining=sorted(rem),
                         status='CLOSED' if not rem else 'OPEN')
        ncell_closed += len(closed)
summary = dict(origin=old['origin'], parent_rows=len(rows),
               parents_closed=sum(1 for r in rows.values() if r['status'] == 'CLOSED'),
               parents_open=sum(1 for r in rows.values() if r['status'] == 'OPEN'),
               cells_closed=ncell_closed,
               cells_remaining=sum(len(r['remaining']) for r in rows.values()),
               certificates=len(new.get('new_files', [])))
out = dict(summary=summary, rows=rows)
(HERE / 'Rows.json').write_text(json.dumps(out, indent=1) + '\n')
print('Rows.json written:', summary)
