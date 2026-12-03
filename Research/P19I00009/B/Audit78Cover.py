"""Independent exact integer owner-height spectra and parent binding for h78."""
from hashlib import sha256
import gzip
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import R, registry
from PriceGraft78 import verify

HERE=Path(__file__).resolve().parent
PIVOT=854308671269
SECOND=17970716453
ROOT={19:30,(19**31-1)//18:12,130027:78}
CAP=10**2400


def vp(n,p):
    c=0
    while n%p==0:
        n//=p;c+=1
    return c


def arithmetic(rows):
    assert all(type(p) is type(e) is int and p>2 and p%2 and e>0 for p,e in rows.items())
    odd_count=sum(e%2 for e in rows.values())
    if odd_count>1 or any(e%2 and not(p%4==e%4==1) for p,e in rows.items()):return
    x=prod(p**e for p,e in rows.items())
    s=prod((p**(e+1)-1)//(p-1) for p,e in rows.items())
    if s>2*x:return
    u=s//(s&-s)
    if any(vp(u,p)>e for p,e in rows.items()):return
    d=u//gcd(x,u)
    if x*d<=CAP:return x,d


def children(rows,p):
    x,d=arithmetic(rows)
    assert p not in rows and d%p==0 and registry()(p)
    lo=vp(d,p);hi=lo
    multiplier=x*d
    choices=[]
    while multiplier<=CAP:
        if arithmetic({**rows,p:hi}) is not None:choices.append(hi)
        hi+=1;multiplier*=p
    assert multiplier//p<=CAP<multiplier
    return lo,hi,choices


def main():
    assert __debug__ and R.T in ROOT and all(registry()(p) for p in ROOT)
    path=HERE/'Packets/H78Graft.json.gz'
    raw=gzip.decompress(path.read_bytes())
    assert sha256(raw).hexdigest()=='41fee418f4b6ba8a97580c7e2a42ddda7b5fa494b4a046d6f1fa39e3ccfe5919'
    doc=json.loads(raw); assert doc['h']==78
    first=None;seconds={};res=[];counts={}
    def audit(rows,prefix,node):
        nonlocal first
        tag,*a=node
        counts[tag]=counts.get(tag,0)+1
        assert arithmetic(rows) is not None
        if tag=='split':
            p,cs=a;lo,hi,ks=children(rows,p)
            assert cs.keys()=={str(e) for e in ks}
            if not prefix:
                assert p==PIVOT
                first=(lo,hi,ks)
            if len(prefix)==1 and p==SECOND:
                seconds[prefix[0][1]]=(lo,hi,ks)
            for e in ks:audit({**rows,p:e},(*prefix,(p,e)),cs[str(e)])
        elif tag=='open':
            assert not a;res.append(prefix)
        else:
            assert tag in {'odd','cost','stock'}
    audit(ROOT,(),doc['tree'])
    res.sort()
    assert len(res)==35 and counts['split']==33
    price=json.loads((HERE/'Packets/H78PriceGraft.json').read_bytes())
    checked=verify(price)
    projected=[prefix for i,prefix in enumerate(res) if i not in set(price['price_indices'])]
    assert projected==checked['open_prefixes']==[((PIVOT,e),) for e in (2,4,6,8,10)]
    print(json.dumps(dict(first=first,second=seconds,split_counts=counts,price_open=projected)))

if __name__=='__main__':main()
