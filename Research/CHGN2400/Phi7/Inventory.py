"""Check the frozen f6 exact-cell denominator and historical overlap."""
from hashlib import sha256
from pathlib import Path
import json

root=Path(__file__).resolve().parents[2]
raw=(root/'Dec02Frontier2400/NineteenDomains/Q10RowCoverage.json').read_bytes().replace(b'\r\n',b'\n')
assert sha256(raw).hexdigest()=='372bb506add1b498c8b03fa6244ff42aee1d82836179bcf29867abf49ba60d4b'
row=json.loads(raw)['remaining']['6']
history=json.loads((root/'ProofTreeV22/Results.json').read_bytes())['proved_q46_cells']
new={256,250,248}
assert len(set(row))==len(row)==114 and new<=set(row)
assert not any(r['query'].startswith('19x46.q10.f6.h') for r in history)
print('Frozen f6: 114 - 0 V22 - 3 new = 111 scoped heights remaining; run the exact replays first.')
