"""Optional discovery: quick Pocklington certificate construction for missing large bases."""
from pathlib import Path
from math import gcd,prod
from functools import lru_cache
import json,sys
from sympy import isprime, factorint
H=Path(__file__).resolve().parent;pk=H/'Pock.json';cert=json.loads(pk.read_text()) if pk.exists() else {}
@lru_cache(None)
def attempt(q):
    if q<2**64:return isprime(q)
    if str(q) in cert:return True
    if not isprime(q):return False
    try:fs=factorint(q-1,limit=4000)
    except ValueError:return False  # optional discovery only
    out=[];F=1
    for p,e in sorted(fs.items(),reverse=True):
        p,e=int(p),int(e)
        if not attempt(p):continue
        for a in range(2,100):
            if pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1:break
        else:continue
        out.append((p,e,a));F*=p**e
        if F*F>q:cert[str(q)]=out;return True
    return False
if __name__=='__main__':
    for j,q in enumerate(json.loads((H/'Prove.json').read_text())):
        attempt(q)
        if j%50==0:pk.write_text(json.dumps(cert,separators=(',',':')))
    pk.write_text(json.dumps(cert,separators=(',',':')));print('Pock records',len(cert))
