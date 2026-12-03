"""Stock-only original h6 (12,6) replay, no producer or scratch dependencies."""
from pathlib import Path
from hashlib import sha256
import json,runpy,gzip
D=Path(__file__).resolve().parent;G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];v=M['Verify'];p=43534329360652033;import sys
case=sys.argv[1] if len(sys.argv)>1 else '12';assert case in ('12','18');e,q,x=(12,80636227929705821777,6) if case=='12' else (18,8311788152537,12);f=D/f'H6E{e}S{x}.json.gz';o=json.loads(gzip.decompress(f.read_bytes()));ss=M['seed'](2,6)+f'exact {p} {e}\nexact {q} {x}\n';assert __debug__ and o['seed']==ss and (o['e'],o['x'])==(e,x);from BigPrime import PrimeRegistry
base=G['registry']();reg=lambda p:base(p) or (str(p) in o['ecpp'] and PrimeRegistry({str(p):o['ecpp'][str(p)]})(p));r=v.verify_summary(ss,o['tree'],registry=reg,depth_limit=254,collect_open=False);assert r.proved;print(json.dumps(dict(f=2,h=6,e=e,q=q,x=x,closed=r.closed_leaves,open=r.open_leaves,sha256=sha256(f.read_bytes()).hexdigest())))
