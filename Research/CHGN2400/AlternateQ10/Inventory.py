"""Count the pinned f12 canonical inventory after its exact exclusions."""
from hashlib import sha256
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[3]
raw=(ROOT/'Research/Dec02Frontier2400/NineteenDomains/Q10RowCoverage.json').read_bytes().replace(b'\r\n',b'\n')
assert sha256(raw).hexdigest()=='372bb506add1b498c8b03fa6244ff42aee1d82836179bcf29867abf49ba60d4b'
heights=json.loads(raw)['remaining']['12']
archive=json.loads((ROOT/'Research/ProofTreeV22/Results.json').read_bytes())['proved_q46_cells']
prefix='19x46.q10.f12.h'
history={int(row['query'].removeprefix(prefix)) for row in archive if row['query'].startswith(prefix)}
new={216,218}
assert history=={220,222,226,228,232,234,236,238,240,246,248,250,256,262,268,270}
assert len(set(heights))==len(heights)==122 and not (history&new) and history|new<=set(heights)
remaining=sorted(set(heights)-history-new,reverse=True)
assert len(remaining)==104
print('Frozen f12: 122 - 16 V22 - 2 new = 104 scoped residual heights; run both exact replays first.')
print(remaining)
