"""Third proof of the two new (31,2) canonical first fibers; absent roots checked per row."""
import gzip,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from ForestAudit import lower,primes,prime,sigma
x=json.loads(gzip.decompress((H.parent/'Hybrid'/'StatesV2-31.json.gz').read_bytes()));primes.update(x['ecpp']);seen=set();assert 31**2+31+1==3*331 and prime(331)
for tr in x['trees']:
    P=list(map(tuple,tr['rows'])); p,e=P[1];assert P==[(31,2),(331,e)] and e not in seen and e in (172,280);seen.add(e)
    roots=tr['roots'];own=dict(tr['owners']);assert len(set(roots))==len(roots) and len(own)==len(tr['owners']);assert lower(P,roots,own,tr['head'],str((31,2,331,e)),(19,7,11))
assert seen=={172,280};print('PASS two complete first fibers, not root31 closure')
