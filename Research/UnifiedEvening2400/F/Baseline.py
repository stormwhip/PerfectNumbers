"""Non-arithmetic audit of direct entrypoint coverage; no changes to ledger."""
import json
from collections import Counter
from pathlib import Path
if not __debug__:raise RuntimeError('do not disable assertions')
A=Path(__file__).resolve().parents[2]/'AstraFinalAfternoon2400'
read=lambda path: json.loads((A/path).read_bytes())
entries=read('Results.json')['Entries'];manifest=read('ReplayManifest.json')
runners={v[0] for v in manifest.values()}
assert all((A/u).is_file() for u in runners)
assert all((A/s[1:]).is_file() for row in manifest.values() for s in row[1:] if s.startswith('@'))
assert all((A/e[k]).is_file() for e in entries for k in ('Proof','IndependentReview','Certificate','Verifier'))
ov=[e for e in entries if 'Overnight' in e['Verifier']];assert len(ov)==19 and len({e['Verifier'] for e in ov})==7
assert all(e['Verifier'] not in runners for e in ov)
assert Counter(e['Status'] for e in entries)=={'VERIFIED_CONDITIONAL':867,'VERIFIED_FULL':3}
print('PASS direct paths and counts:',len(manifest),len(entries),len(ov),'overnight rows absent from direct manifest invocation')
