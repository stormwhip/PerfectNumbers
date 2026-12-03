"""Cover a bounded high near-origin band, both classes modulo 3."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import sys
from time import monotonic

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'NearPilot'))
from Replay import need, n, strict

LOW, HIGH = 10**7, 10**8
WIDTH = 5_000_000


def scope(lo, hi):
    need(LOW <= lo < hi <= HIGH and hi-lo<=WIDTH,'bad band endpoints')
    need([r for r in range(1,7) if n.sig(r)%7]==[1],'wrong mod-7 prerequisite')
    out={}
    for c in (1,29):
        for q in range(lo+1+(c-lo-1)%84,hi+1,84):
            if gcd(q*(q+1),n.BANS*n.P*n.S)!=1 or not n.prime(q):
                continue
            z=n.sig(q)
            if gcd(z,n.BANS)!=1:
                continue
            need(gcd(q,n.X*n.D)==1 and q not in n.REFUNDS,'exterior assumption fails')
            i,j=n.value(z,n.P),n.value(z,n.S)
            need(0<=i<=268 and 0<=j<=101,'unexpected true return')
            out[q]=(i,j)
    return out


def check(rec):
    need(__debug__,'inherited assertions must be on')
    need(set(rec)=={'lo','hi','witnesses'},'invalid receipt schema')
    lo,hi=rec['lo'],rec['hi']; need(type(lo)==type(hi)==int,'invalid endpoint')
    domain=scope(lo,hi); seen=set(); hits=Counter()
    for k,tree in rec['witnesses'].items():
        q=int(k)
        need(str(q)==k and q in domain and q not in seen,'out-of-domain or repeated q')
        need(strict(q,domain[q],tree),f'non-strict proof at {q}')
        seen.add(q); hits[domain[q],q%3]+=1
    need(seen==domain.keys(),'incomplete band coverage')
    return {'lo':lo,'hi':hi,'excluded':len(seen),'remaining':len(domain)-len(seen),
            'byReturnAndMod3':{f'{i},{j};{c}':v for ((i,j),c),v in sorted(hits.items())}}


def evaluate(path):
    start=monotonic()
    raw=path.read_bytes()
    data=check(json.loads(gzip.decompress(raw),object_pairs_hook=n.unique_object))
    data['sha256']=sha256(raw).hexdigest()
    print(json.dumps(data,sort_keys=True),flush=True)
    print(f'PASS {path.name} {monotonic()-start:.3f}s',flush=True)
    return data


if __name__=='__main__':
    args=sys.argv[1:]
    complete='--complete' in args
    inputs=[Path(p) for p in args if p!='--complete'] or sorted(HERE.glob('Band*.json.gz'))
    need(bool(inputs),'no certificate bands')
    prev=LOW if complete else None
    total=0
    for p in inputs:
        result=evaluate(p)
        need(prev is None or prev==result['lo'],'gapped or overlapping bands')
        prev=result['hi']
        total+=result['excluded']
    if complete:
        need(prev==HIGH and len(inputs)==18 and total==266634,'complete exterior band not reproduced')
        print(f'PASS complete exterior band ({LOW},{HIGH}], {total} exact pairs',flush=True)
