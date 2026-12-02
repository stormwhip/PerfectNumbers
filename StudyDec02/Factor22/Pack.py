"""Aggregate per-process GMP-ECM measurements without throwing away stderr/version/actual B2."""
from pathlib import Path
import json,re
H=Path(__file__).resolve().parent
out=[]
for j in sorted(H.glob('*.json')):
 if not j.with_suffix('.log').is_file():continue
 r=json.loads(j.read_bytes());log=j.with_suffix('.log').read_text();r['gmpOutput']=log.splitlines();out.append(r)
if not out:raise SystemExit('No raw experiments to pack')
(H/'Measurements.json').write_text(json.dumps(out,indent=1)+'\n');print(len(out),sum(r['CPU'] for r in out),sum(r['wall'] for r in out),sum(r['completedStage2'] for r in out));assert all(r['returncode'] in (0,-24,-9) or r['factors'] for r in out)
