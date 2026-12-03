"""Verify separate scoped row tallies after exact replays."""
from hashlib import sha256
from pathlib import Path
import json

root=Path(__file__).resolve().parents[2]
raw=(root/'Dec02Frontier2400/NineteenDomains/Q10RowCoverage.json').read_bytes().replace(b'\r\n',b'\n')
assert sha256(raw).hexdigest()=='372bb506add1b498c8b03fa6244ff42aee1d82836179bcf29867abf49ba60d4b'
rows=json.loads(raw)['remaining']
ledger=json.loads((root/'ProofTreeV22/Results.json').read_bytes())['proved_q46_cells']
for f,new,old_count,raw_count,want in ((4,{276},15,143,127),(12,{214,216,218},16,122,103)):
    prefix=f'19x46.q10.f{f}.h'
    old={int(x['query'].removeprefix(prefix)) for x in ledger if x['query'].startswith(prefix)}
    heights=set(rows[str(f)])
    assert len(old)==old_count and len(heights)==len(rows[str(f)])==raw_count and (old|new)<=heights and not (old&new)
    remain=heights-old-new
    assert len(remain)==want
    print(f'f{f}: {raw_count} frozen - {old_count} V22 - {len(new)} alternate proofs = {want} scoped remaining.')
    print(sorted(remain,reverse=True))
