"""Price pairwise disjoint nonsquare rough cyclotomic blocks on costly h1 pairs."""
from functools import cache
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1BatchSupport import CAP,divisors,tree,sieve,strip,load,project
from H1Roadblock import O,R


@cache
def cyclo(p,n):
    ds=[d for d in range(1,n+1) if n%d==0]
    parts={}
    for d in ds:
        a,b=divmod(p**d-1,prod(v for k,v in parts.items() if d%k==0))
        assert b==0 and a>0
        parts[d]=a
    ans=tuple(v for k,v in parts.items() if k!=1)
    assert prod(ans)==R.C.sigma(p,n-1)
    return ans


def components(blocks):
    ans=[]
    for a in blocks:
        rest=[]
        for b in ans:
            if gcd(a,b)>1:a*=b
            else:rest.append(b)
        ans=rest+[a]
    assert prod(ans)==prod(blocks)
    assert all(gcd(a,b)==1 for i,a in enumerate(ans) for b in ans[:i])
    return ans


def run():
    assert __debug__
    z=load('H1AllOwnersReceipt.json'); last=load('H1BatchSupportReceipt.json')
    coords=lambda rows:{tuple(r[:2]) for r in rows}
    old=coords(last['survivors']); gone=coords(z['excluded']); live=coords(z['survivors'])
    assert z['scope']==last['scope']==[18,1] and z['fixed_v3']==last['fixed_v3']==0 and last['full']
    assert len(old)==len(last['survivors'])==last['remaining_pairs']==z['prior']
    assert len(gone)==len(z['excluded'])
    assert not live&gone and live|gone==old and len(live)==len(z['survivors'])==z['remaining_pairs']
    selected=[(p,e,f) for p,e,f,_ in z['survivors'] if f>=2350]
    reg=O.owner_registry(); root=tree(sieve(CAP)); stats=[]
    def support(D):
        found=tuple(divisors(D,root))
        assert 2 not in found and len(found)==len(set(found)) and all(reg(p) for p in found)
        assert gcd(strip(D,found),root[0])==1
        return found
    def reserve(fixed,D,owners):
        raw=[a for p,e in fixed.items() for a in cyclo(p,e+1)]
        blocks=[strip(a,(*fixed,2,*owners)) for a in raw]
        assert prod(blocks)==strip(D,owners)
        ns=sum(isqrt(a)**2!=a for a in components(blocks))
        stats.append([*list(fixed.items())[-1],len(blocks),ns])
        return (CAP+1)**ns
    labels=load('H1Support31Receipt.json')['least_extra_prime_labels']
    result=project(selected,labels,(),reg,reserve,known_support=support)
    return dict(scope=[18,1],fixed_v3=0,prior=len(live),remaining_pairs=len(live)-len(result['excluded']),
                blocks=stats,**result)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1CycloRoughReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
