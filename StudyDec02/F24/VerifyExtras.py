"""Cold-validate transferred firsts and sibling completions; no factor queries."""
import json,sys,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent; R=H.parents[1];sys.path.insert(0,str(R/'Research/Key11x6'));import Verify as V
if not __debug__:raise SystemExit('requires assertions')
V.bind(R);staged=R/'Research/Key11x6/Stage2';complete=[]; fs0,tail=V.independent_dom([(11,6)],45319,(),());assert len(fs0)==98 and tail==514
for registered in (18,22):
 file=H/f'Supplement{registered}.json';d=json.loads(file.read_bytes());assert set(d['cases'])==({'2','8'} if registered==18 else {'4','6','10','12'}) and d['f']==registered;f=d['f'];assert f in fs0 and f in (18,22);old=json.loads((staged/f'F{f}Split0.json').read_bytes());rows=[(11,6),(45319,f)];assert rows==list(map(tuple,old['rows'])) and not old['pr'] and not old['ab'];proof=old['proof'];rec=json.loads((H/'Recovered18.json').read_bytes()) if f==18 else {'cases':{},'ecpp':{},'pocklington':{}};assert f!=18 or set(rec['cases'])=={'10','12'};proof['child'].update(rec['cases']);old['pocklington'].update(rec['pocklington']);old['ecpp'].update(rec['ecpp']);old['ecpp'].update(d['ecpp']);ck=V.Verify(old['pocklington'],old['ecpp']);proof['child'].update(d['cases']);result=ck.verify(rows,(),(),proof,allow_partial=True);print('sibling',f,json.dumps(result),flush=True);
 if not result['open']:complete.append(f)
assert sorted(complete)==[18,22]
print('extra complete firsts',sorted(complete),flush=True)
