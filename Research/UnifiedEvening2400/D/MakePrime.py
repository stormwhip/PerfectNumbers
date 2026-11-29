"""Discovery only: create recursive Lucas certificates for graph vertices."""
from pathlib import Path
from sympy import factorint,primitive_root
import json
P=Path(__file__).resolve().parent; G=json.loads((P/'Expanded.json').read_text());need={int(x) for x in G}|{y for v in G.values() for y in v}; C={}
while need:
 x=need.pop()
 if x<=30000 or x in C:continue
 ds=sorted(map(int,factorint(x-1)));C[x]=[int(primitive_root(x)),ds];need.update(ds)
(P/'PrimeProof.json').write_text(json.dumps(C,separators=(',',':'))+'\n'); print('prime proofs',len(C))
