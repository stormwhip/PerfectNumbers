"""Bounded fixed-Euler h1/v3=0 cover at the compulsory owner 5."""
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
H=HERE.parents[1]
sys.path.insert(0,str(H))
from H1F18 import F, O, R, T, S, state
from H1CycloRough import cyclo, components
from H1BatchSupport import divisors, sieve, strip, tree

B=10**2400
SMALL=1000
ROUGH=10**6


def val(n,p):
    assert n>0
    a=0
    while n%p==0:
        n//=p
        a+=1
    return a


def sig_mod(p,e,m):
    d=p-1
    return ((pow(p,e+1,m*d)-1)%(m*d))//d


@cache
def inputs():
    reg=O.owner_registry()
    assert all(reg(p) for p in (*F,3,5,4241))
    assert F=={19:30,T:18,S:1} and S==42409 and S%4==1
    sigma=R.C.sigma
    assert sigma(19,30)==T and sigma(S,1)==2*5*4241
    X,Y,D=state(F)
    z=sigma(T,18)//(19*S)
    assert 19*S*z==sigma(T,18) and z%19==1 and D==5*4241*z
    # Refind the complete cheap support of the one identical block.
    ps=sieve(ROUGH)
    rt=tree(ps)
    supp=tuple(divisors(z,rt))
    assert all(reg(p) for p in supp)
    assert gcd(strip(z,supp),rt[0])==1
    return X,D,z,supp,tree(sieve(SMALL))


def owner_advance(fixed,D,known,booked,lo):
    """Exact least compatible power; other owners remain prepaid at `lo`."""
    y=prod(R.C.sigma(q,f) for q,f in fixed.items())
    gap={p:e-val(y,p) for p,e in fixed.items()}
    moduli=[3,*[p**(a+1) for p,a in gap.items()]]
    out={}
    for p in known:
        e=lo[p]
        u=p**e
        cap=B//(booked//u)
        while u<=cap:
            if all(sig_mod(p,e,m) for m in moduli):
                out[p]=u//p**lo[p]
                break
            u*=p*p
            e+=2
        else:
            return None
    return out


def run():
    assert __debug__
    X0,D0,Z,zc,rt=inputs()
    cert=O.owner_registry()
    def abundant(lower):
        return prod(R.C.sigma(p,k) for p,k in lower.items())>2*prod(p**k for p,k in lower.items())
    # Z has no prime <= ROUGH outside zc. If the peeled Z merges into other
    # blocks, the larger minimum prime bound can still be used on a merged
    # nonsquare only when the whole residual component is coprime to rt.
    # In this cheap pass use SMALL+1 for every distinct residual component,
    # except an isolated Z component, for which ROUGH+1 is certified.
    remaining=[]; gone={}; stats={}; cache_block=strip(Z,zc)
    for e in range(2,B.bit_length(),2):
        assert D0%5==0 and D0%25!=0
        if X0*D0*5**(e-1)>B:
            break
        def cut(why):
            gone[str(e)]=why
            stats[why]=stats.get(why,0)+1
        fixed={**F,5:e}
        child=state(fixed)
        if child is None:
            cut('state'); continue
        X,Y,D=child
        if D%3==0:
            cut('3'); continue
        known=tuple(sorted(p for p in {4241,*zc,*divisors(D,rt)} if D%p==0))
        assert all(p not in fixed and cert(p) for p in known)
        lo={p:(lambda v:v+v%2)(val(D,p)) for p in known}
        if abundant({**fixed,**lo}):
            cut('abundance'); continue
        blocks=components([strip(z,tuple(fixed)+known+(2,)) for p,h in fixed.items() for z in cyclo(p,h+1)])
        rough=strip(D,known)
        assert prod(blocks)==rough and gcd(rough,rt[0])==1
        if cache_block in blocks:
            parity=prod((ROUGH+1) if b==cache_block else (SMALL+1) for b in blocks if isqrt(b)**2!=b)
        else:
            parity=prod(SMALL+1 for b in blocks if isqrt(b)**2!=b)
        booked=X*rough*parity*prod(p**lo[p] for p in known)
        if booked>B:
            cut('parity');continue
        adv=owner_advance(fixed,D,known,booked,lo)
        if adv is None:
            cut('empty_owner');continue
        total=booked*prod(adv.values())
        if total>B:
            cut('owner_size');continue
        remaining.append([e,len(str(total))-1])
    assert 2*(len(gone)+len(remaining))+2==e
    return dict(scope=[18,1,0],target=5,strict_tail=e,excluded=gone,stats=stats,open=remaining)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:
        assert z==json.loads((HERE/'H1FiveReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
