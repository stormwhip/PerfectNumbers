"""Pinned selection of bounded certificates; no discovery-tree dependency at checkout."""
import json,gzip,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent

def rows(manifest='BoundedList.json'):
    seen=set();packet=json.loads((HERE/manifest).read_bytes())
    for name,digest in packet:
        if not isinstance(name,str) or Path(name).name!=name or name in seen:raise ValueError('bad bounded inventory')
        seen.add(name);f=HERE/'Bounded'/name;raw=gzip.decompress(f.read_bytes())
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('bounded payload hash mismatch')
        yield f,json.loads(raw)

def discover_inventory(max_K=None):
    # Explicit maintainer command, never called by the cold verifier.
    files=sorted((HERE/'Bounded').glob('*.json.gz'));chosen={}
    for f in files:
        coord,trail=f.name.split('-K');K=int(trail.split('.')[0]);
        if max_K is not None and K>max_K:continue
        if coord not in chosen or K<chosen[coord][0]:chosen[coord]=(K,f)
    items=[[f.name,hashlib.sha256(gzip.decompress(f.read_bytes())).hexdigest()] for _,f in sorted(chosen.values(),key=lambda v:v[1].name)]
    if not items:raise ValueError('no packets')
    return json.dumps(items,indent=1)+'\n'
