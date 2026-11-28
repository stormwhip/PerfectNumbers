"""Merge audit joint chunks, compare with the overnight certificate, check the projection claim."""
import json, glob
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT = HERE.parents[0] / 'Overnight19-46' / 'certificate.json'

merged = {}
for fn in glob.glob(str(HERE / 'joint_audit_*.json')):
    merged.update(json.load(open(fn)))
assert len(merged) == 238, len(merged)
for key, v in merged.items():
    f, g = map(int, key.split(','))
    assert f in range(2, 29, 2) and g in range(2, 35, 2)

audited_ex = {(int(k.split(',')[0]), int(k.split(',')[1])) for k, v in merged.items() if v['VgtB']}
cert = json.load(open(CERT))
cert_ex = {(r['f'], r['g']) for r in cert['joint_exclusions']}
assert len(cert_ex) == 81
print('audited excluded pairs:', len(audited_ex))
print('certificate pairs     :', len(cert_ex))
print('exact set match       :', audited_ex == cert_ex)
print('symmetric difference  :', sorted(audited_ex ^ cert_ex))
print('E>1 count over all 238:', sum(1 for v in merged.values() if v['E'] > 0),
      'max E per pair:', max(v['E'] for v in merged.values()))
# projection statement: f=2 survives for all g, and g=2 survives for all f
mi = {(int(k.split(',')[0]), int(k.split(',')[1])): v for k, v in merged.items()}
row2 = sorted(g for (f, g), v in mi.items() if f == 2 and not v['VgtB'])
col2 = sorted(f for (f, g), v in mi.items() if g == 2 and not v['VgtB'])
print('f=2 row surviving g:', row2)
print('g=2 column surviving f:', col2)
print('projections unchanged:', row2 == list(range(2, 35, 2)) and col2 == list(range(2, 29, 2)))
json.dump({'excluded': sorted(audited_ex), 'E_counts': {k: v['E'] for k, v in merged.items()},
           'row_f2': row2, 'col_g2': col2,
           'V_gt_B_count': len(audited_ex)}, open(HERE / 'joint_audit_merged.json', 'w'), indent=0)
