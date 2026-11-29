"""Third arithmetic on positive prefixes of 19^276 (exact Euler-budget and affine ECPP)."""
import gzip,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from ForestAudit import lower,primes,sigma,prime
from math import prod
T=1176672733;U=244980869729503357305949;Q=90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529
x=json.loads(gzip.decompress((H.parent/'Hybrid'/'States.json.gz').read_bytes()));primes.update(x['ecpp']);expected=[[(19,276),(T,8)],*([ (19,276),(T,16),(Q,k)] for k in (2,4)),*([(19,276),(T,28),(U,k)] for k in (8,12))];seen=[]
for tr in x['trees']:
    P=list(map(tuple,tr['rows']));assert P in expected and P not in seen;seen.append(P)
    assert all(prod(sigma(p,e) for p,e in P[:i])%q==0 for i,(q,h) in enumerate(P) if i)
    roots=tr['roots']; edges=tr['owners'];assert len(set(roots))==len(roots) and len(dict(edges))==len(edges)
    assert lower(P,roots,dict(edges),tr['head'],'19:276 '+str((P[1][1],P[-1][1] if len(P)>2 else 0)))
assert len(seen)==5
print('PASS five strict 19:276 conditional terminals. No full-key claim.')
