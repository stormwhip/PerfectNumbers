"""Batched exact trial support for the whole retained h1/v3=0 cover."""
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1SecondBand import load,parent,project,OWNER_CAP,sieve,strip
from H1Roadblock import O,R

CAP=4000000


def tree(primes):
    level=[(prod(primes[i:i+64]), primes[i:i+64], None) for i in range(0,len(primes),64)]
    while len(level)>1:
        level=[(a[0]*b[0],a,b) for a,b in zip(level[::2],level[1::2])]+(level[-1:] if len(level)%2 else [])
    return level[0]


def divisors(n,node):
    whole,left,right=node
    n=gcd(n,whole)
    if n==1:return
    if right is None:
        yield from (p for p in left if n%p==0)
    else:
        yield from divisors(n,left)
        yield from divisors(n,right)


def run(full):
    assert __debug__
    z=parent(True); assert z==load('H1OwnerGuardJointReceipt.json')
    labels=tuple(load('H1Support31Receipt.json')['least_extra_prime_labels'])
    near=load('H1NearReceipt.json'); joint=load('H1NearJointReceipt.json')
    rough=load('H1RoughParityReceipt.json'); deep=load('H1RoughParityDeepReceipt.json'); finish=load('H1RoughParityFinishReceipt.json')
    second=load('H1SecondBandReceipt.json')
    closed=[tuple(x[:2]) for receipt in (near,joint,rough,deep,second) for x in receipt['excluded']]+[tuple(finish['excluded'])]
    assert len(closed)==len(set(closed)); known=set(closed)
    available={(p,e) for p,e,f in z['joint_floors']}
    assert len(available)==len(z['joint_floors'])==z['remaining_pairs']
    assert available=={(int(p),e) for p,hs in z['open'].items() for e in hs}
    assert known<=available and len(available)-len(known)==second['remaining_pairs']
    pairs=sorted((p,e,f) for p,e,f in z['joint_floors'] if (p,e) not in known and (full or f>=2350))
    primes=sieve(CAP); root=tree(primes); reg=O.owner_registry()
    pool=tuple(p for p in primes if 2<p<=OWNER_CAP)
    assert 4241 in pool and len(primes)==283146
    checked=0
    def reserve(fixed,D,owners):
        nonlocal checked
        found=tuple(divisors(D,root)); checked+=1
        assert len(found)==len(set(found)) and all(reg(p) for p in found) and set(owners)<=set(found)
        peeled=[strip(R.C.sigma(p,e),(*fixed,2,*found)) for p,e in fixed.items()]
        residue=prod(peeled)
        assert residue==strip(D,found) and gcd(residue,root[0])==1
        if any(gcd(a,b)>1 for i,a in enumerate(peeled) for b in peeled[:i]):peeled=[residue]
        debt=sum(isqrt(a)**2!=a for a in peeled)
        return (CAP+1)**debt*prod(p for p in found if p not in owners and R.C.valuation(D,p)%2)
    result=project(pairs,labels,pool,reg,reserve)
    return dict(scope=[18,1],fixed_v3=0,full=full,support_queries=checked,prior=len(available)-len(known),
                remaining_pairs=len(available)-len(known)-len(result['excluded']),**result)


if __name__=='__main__':
    z=run('--full' in sys.argv)
    if '--check' in sys.argv:assert z==load('H1BatchSupportReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
