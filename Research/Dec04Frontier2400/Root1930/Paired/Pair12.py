"""Stock-only original h6 (12,6) replay, no producer or scratch dependencies."""
from pathlib import Path
from hashlib import sha256
import json,runpy,gzip
D=Path(__file__).resolve().parent;G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];v=M['Verify'];p=43534329360652033;q=80636227929705821777;f=D/'H6E12S6.json.gz';o=json.loads(gzip.decompress(f.read_bytes()));ss=M['seed'](2,6)+f'exact {p} 12\nexact {q} 6\n';assert __debug__ and o['seed']==ss and (o['e'],o['x'])==(12,6);from BigPrime import PrimeRegistry
base=G['registry']();reg=lambda p:base(p) or (str(p) in o['ecpp'] and PrimeRegistry({str(p):o['ecpp'][str(p)]})(p));r=v.verify_summary(ss,o['tree'],registry=reg,depth_limit=254,collect_open=False);assert r.proved;print(json.dumps(dict(f=2,h=6,e=12,q=q,x=6,closed=r.closed_leaves,open=r.open_leaves,sha256=sha256(f.read_bytes()).hexdigest())))
