"""Disjoint h1/v3=0 lower-band proof via joint capacity and rough ordinary parity."""
from functools import cache
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1OwnerGuard import run as parent
from H1NearJoint import OWNER_CAP,project
from H1RoughParity import sieve,strip
from H1Roadblock import O,R


@cache
def load(path):return json.loads((H/path).read_bytes())


def run():
    assert __debug__
    z=parent(True); assert z==load('H1OwnerGuardJointReceipt.json')
    prefix=load('H1NearReceipt.json'); dp=load('H1NearJointReceipt.json'); rough=load('H1RoughParityReceipt.json')
    deep=load('H1RoughParityDeepReceipt.json'); finish=load('H1RoughParityFinishReceipt.json')
    high={(p,e) for p,e,f in z['joint_floors'] if f>=2385}
    solved=[*(x[:2] for x in prefix['excluded']),*(x[:2] for x in dp['excluded']),
            *(x[:2] for x in rough['excluded']),*(x[:2] for x in deep['excluded']),finish['excluded']]
    assert len(solved)==len(high)==len(set(map(tuple,solved))) and set(map(tuple,solved))==high
    prior=z['remaining_pairs']-len(high); assert prior==finish['remaining_pairs']
    selected=sorted((p,e,f) for p,e,f in z['joint_floors'] if 2370<=f<2385)
    assert selected and all((p,e) not in high for p,e,f in selected)
    labels=tuple(load('H1Support31Receipt.json')['least_extra_prime_labels'])
    primes=sieve(4000000); reg=O.owner_registry()
    assert OWNER_CAP<primes[-1] and len(primes)==283146
    budget=[0]; rough_stats=[]
    def extra(fixed,D,owners):
        found=tuple(p for p in primes if D%p==0)
        assert all(reg(p) for p in found) and not set(found)&set(fixed) and set(owners)<=set(found)
        clean=[strip(R.C.sigma(p,e),(*fixed,2,*found)) for p,e in fixed.items()]
        assert prod(clean)==strip(D,found)
        if any(gcd(a,b)>1 for i,a in enumerate(clean) for b in clean[:i]):clean=[prod(clean)]
        debt=sum(isqrt(b)**2!=b for b in clean)
        new=prod(p for p in found if p not in owners and R.C.valuation(D,p)%2)
        budget[0]+=len(primes); rough_stats.append([list(fixed.items())[-1],debt,len(str(new))-1])
        return new*4000001**debt
    owner_pool=tuple(p for p in sieve(OWNER_CAP) if p!=2)
    assert max(owner_pool)<=OWNER_CAP and 4241 in owner_pool
    result=project(selected,labels,owner_pool,reg,extra)
    return dict(scope=[18,1],fixed_v3=0,prior=prior,remaining_pairs=prior-len(result['excluded']),
                rough_trial_divisions=budget[0],rough_stats=rough_stats,**result)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert json.loads(json.dumps(z))==load('H1SecondBandReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
