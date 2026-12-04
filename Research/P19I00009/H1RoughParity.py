"""Disjoint unpaid nonsquare rough blocks in 20 exact h1 near-threshold pairs."""
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1NearJoint import OWNER_CAP,run as parent
from H1Roadblock import F,O,R,state


def strip(n,bases):
    for p in bases:
        while n%p==0:n//=p
    return n


def sieve(n):
    primes=bytearray(b'\1')*(n+1);primes[:2]=b'\0\0'
    for p in range(2,isqrt(n)+1):
        if primes[p]:primes[p*p:n+1:p]=b'\0'*((n-p*p)//p+1)
    return tuple(p for p in range(2,n+1) if primes[p])


def run(deeper=False,finish=False):
    assert __debug__
    z=parent(); assert z==json.loads((H/'H1NearJointReceipt.json').read_bytes())
    out=project(z,deeper or finish)
    if not finish:return out
    assert out==json.loads((H/'H1RoughParityDeepReceipt.json').read_bytes())
    [(p,e,floor,debt,_,pairwise)]=out['open']
    assert (p,e)==(13,430) and pairwise and debt==2
    owner=1605907
    fixed={**F,p:e}; _,_,D=state(fixed)
    assert OWNER_CAP<owner<out['roughness'] and O.owner_registry()(owner) and R.C.valuation(D,owner)==1
    lb=10**floor*out['roughness']**debt*owner
    assert lb>R.B
    return dict(scope=[18,1],fixed_v3=0,excluded=[p,e],new_owner=owner,
                lower_floor=len(str(lb))-1,remaining_pairs=out['remaining_pairs']-1)


def project(z,deeper):
    reg=O.owner_registry(); cap=1000000; selected=z['survivors']; remaining=z['remaining_pairs']
    if deeper:
        prior=project(z,False); assert prior==json.loads((H/'H1RoughParityReceipt.json').read_bytes())
        cap=4000000; selected=[(p,e,floor,0) for p,e,floor,*_ in prior['open']]; remaining=prior['remaining_pairs']
    primes=sieve(cap)
    assert OWNER_CAP<=cap
    if not deeper:assert len(primes)==78498 and primes[-1]==999983
    excluded=[]; open_=[]; checked=0
    for p,e,floor,_ in selected:
        fixed={**F,p:e}; X,Z,D=state(fixed)
        assert all(reg(q) for q in fixed)
        pieces=[]
        for q,h in fixed.items():
            a=R.C.sigma(q,h)
            pieces.append(strip(a,(*fixed,2)))
        assert D==prod(pieces)
        active=tuple(q for q in primes if D%q==0); checked+=len(primes)
        assert all(reg(q) for q in active)
        blocks=[strip(a,active) for a in pieces]
        assert prod(blocks)==strip(D,active)
        # Disjoint blocks give independent parity premiums. When they are
        # not pairwise coprime, use only the global nonsquare test.
        pairwise=all(gcd(a,b)==1 for i,a in enumerate(blocks) for b in blocks[:i])
        if not pairwise:blocks=[prod(blocks)]
        debts=sum(isqrt(b)**2!=b for b in blocks)
        lb=10**floor*(cap+1)**debts
        row=[p,e,floor,debts,len(str(lb))-1,pairwise]
        (excluded if lb>R.B else open_).append(row)
    assert len(excluded)+len(open_)==len(selected)
    return dict(scope=[18,1],fixed_v3=0,selected=len(selected),roughness=cap+1,
                divisibility_checks=checked,excluded=excluded,open=open_,
                remaining_pairs=remaining-len(excluded))


if __name__=='__main__':
    deeper='--deeper' in sys.argv; finish='--finish' in sys.argv; z=run(deeper,finish)
    if '--check' in sys.argv:
        receipt='H1RoughParityFinishReceipt.json' if finish else 'H1RoughParityDeepReceipt.json' if deeper else 'H1RoughParityReceipt.json'
        assert z==json.loads((H/receipt).read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
