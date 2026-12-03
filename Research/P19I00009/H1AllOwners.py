"""Use every certified compulsory owner <=4M as a payable receiver column."""
from functools import cache
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1BatchSupport import CAP,divisors,tree,sieve,strip,load,parent,project
from H1Roadblock import O,R


def run():
    assert __debug__
    batch=load('H1BatchSupportReceipt.json'); guard=parent(True)
    assert guard==load('H1OwnerGuardJointReceipt.json')
    assert batch['scope']==[18,1] and batch['fixed_v3']==0 and batch['full']
    labels=tuple(load('H1Support31Receipt.json')['least_extra_prime_labels'])
    previous=tuple(load(n+'Receipt.json') for n in ('H1Near','H1NearJoint','H1RoughParity','H1RoughParityDeep','H1SecondBand','H1BatchSupport'))
    dead=[tuple(row[:2]) for receipt in previous for row in receipt['excluded']]+[tuple(load('H1RoughParityFinishReceipt.json')['excluded'])]
    universe={(p,e) for p,e,_ in guard['joint_floors']}
    assert len(universe)==len(guard['joint_floors'])==guard['remaining_pairs']
    assert universe=={(int(p),e) for p,hs in guard['open'].items() for e in hs}
    pairs=batch['survivors']; live={(p,e) for p,e,_,_ in pairs}
    assert len(dead)==len(set(dead)) and len(live)==len(pairs)==batch['remaining_pairs']
    assert set(dead).isdisjoint(live) and universe==set(dead)|live
    root=tree(sieve(CAP)); reg=O.owner_registry(); calls=0
    @cache
    def support(D):
        nonlocal calls
        calls+=1
        found=tuple(divisors(D,root))
        assert 2 not in found and all(reg(p) for p in found)
        assert gcd(strip(D,found),root[0])==1
        return found
    def reserve(fixed,D,owners):
        peeled=[strip(R.C.sigma(p,e),(*fixed,2,*owners)) for p,e in fixed.items()]
        residue=prod(peeled)
        assert residue==strip(D,owners) and set(owners).isdisjoint(fixed)
        if any(gcd(a,b)>1 for i,a in enumerate(peeled) for b in peeled[:i]):peeled=[residue]
        return (CAP+1)**sum(isqrt(a)**2!=a for a in peeled)
    result=project([(p,e,f) for p,e,f,_ in pairs],labels,(),reg,reserve,known_support=support)
    return dict(scope=[18,1],fixed_v3=0,prior=len(live),remaining_pairs=len(live)-len(result['excluded']),
                gcd_supports=calls,**result)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1AllOwnersReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
