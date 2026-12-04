"""Cold-check each t=1 support branch with certified mandatory receiver caps."""
import argparse
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Small'))
from Replay import Compose,certify_ecpp,load_registry,prime64,abundancy,sigma,B,Q,RESEARCH,verify_forest
sys.path.insert(0,str(HERE))
from ReceiverPrice import verified_caps
from Capped import CAPS,install

A,P=CAPS
BRANCHES={'only3':((3,),{5}),'neither':((),{3,5}),'only5':((5,),{3})}


def independent(s,roots,edges,caps):
    # Q^1 fixes all remaining prime exponents to even. This exhaustive
    # recurrence has its own exact power bounds and no search head cutoff.
    friends=prod(roots)*prod(p for p,_ in edges)*prod(s.rows)*s.D
    banned=prod(s.bad)
    by_parent={p:[] for p in set(roots)|{v for v,_ in edges}}
    for child,parent in edges:by_parent[parent].append(child)

    def order(n,p):
        k=0
        while n%p==0:n//=p;k+=1
        return k

    @cache
    def price(z,need):
        e=need+need%2
        p=z**e
        best=B+1
        while p<best and (z not in caps or e<=caps[z]):
            S=(z*p-1)//(z-1)
            if gcd(S,banned)==1:
                R=S
                while (g:=gcd(R,friends))>1:R//=g
                v=p*R
                for q in by_parent[z]:
                    k=order(S,q)
                    if k:v*=price(q,k)
                best=min(v,best)
            p*=z*z
            e+=2
        return best

    ans=s.X
    d=s.D
    for z in roots:
        k=order(d,z)
        d//=z**k
        ans*=price(z,max(k,1))
    return ans*d


def replay(branch,e,caps):
    present,absent=BRANCHES[branch]
    directory=HERE.parent/'Small' if branch=='only5' else HERE
    data=(directory/f'{branch}-{e}.json.gz').read_bytes()
    book=json.loads(gzip.decompress(data))
    assert set(book)=={'ec','pock','edges','roots','bad','head','scope','exponent'}
    assert (book['scope'],book['exponent'])==(branch,e)
    ec,pk=book['ec'],book['pock']
    assert not set(ec)&set(pk)
    registry=load_registry(RESEARCH/'Dec04Frontier2400/LowKeys/Registry.json')

    @cache
    def prime(p):
        assert type(p) is int and p>=2
        if p==Q:return registry(p)
        if p<2**64:return prime64(p)
        k=str(p)
        if k in ec:return certify_ecpp(p,ec[k])
        factors=pk[k]
        F=1
        seen=set()
        for r,k,a in factors:
            assert type(r) is type(k) is type(a) is int and 1<r<p and 1<=k<=p.bit_length() and 1<a<p
            assert r not in seen and prime(r)
            assert pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//r,p)-1,p)==1
            seen.add(r)
            F*=r**k
        assert (p-1)%F==0 and F*F>p
        return True

    rows=[(19,18),(Q,1),(P,e)]
    assert prime(19) and prime(Q) and prime(A) and prime(P)
    assert sigma(19,18)==Q and sigma(Q,1)==2*A*P
    assert Q%4==1 and P%4==3 and 2<=e<=caps[P] and e%2==0
    D=prod(sigma(p,k)//(1+k%2) for p,k in rows)
    X=prod(p**k for p,k in rows)
    roots,edges,bad,head=(book[x] for x in ('roots','edges','bad','head'))
    assert set(present)<=set(roots) and A in roots
    assert absent<=set(bad) and len(bad)==len(set(bad))
    assert all(prime(z) and z not in {*dict(rows),*roots} for z in bad)
    s=Compose.State(rows,present=present,absent=bad)
    assert not s.conflict and s.fixed_euler and s.X==X and s.D==D//gcd(D,X)
    assert all(prime(z) and (s.D%z==0 or z in present) for z in roots)
    I=prod(abundancy(p,k) for p,k in rows)
    for z in roots:
        need=max(1,Compose.valuation(s.D,z))
        I*=abundancy(z,need+need%2)
    assert all(I*abundancy(z,2)>2 for z in set(bad)-absent)
    Compose.validate_forest(s,roots,edges,head,prime)
    lower=Compose.Forest(s,roots,edges,head).lower()[0]
    other=independent(s,roots,edges,caps)
    assert lower>B and other>B
    print(json.dumps(dict(t=1,status='PROVED',whole_fiber=False,branch=branch,exponent=e,
                          roots=len(roots),edges=len(edges),compose_bits=lower.bit_length(),
                          digest=sha256(data).hexdigest())),flush=True)


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--branch',choices=BRANCHES)
    args=parser.parse_args()
    caps=verified_caps()
    assert caps==CAPS
    expected=tuple(range(2,caps[P]+1,2))
    selected=[args.branch] if args.branch else list(BRANCHES)
    if not args.branch:
        # Complete truth table for the presence of 3 and 5. Conditional
        # lower bounds from one support branch are not reused in another.
        verify_forest(HERE.parent/'Small'/'P19f1-P35.forest.json.gz',1,branch='3_and_5_present')
        covered={(True,True)}
    install(Compose)
    for branch in selected:
        for e in expected:replay(branch,e,caps)
        print(json.dumps(dict(t=1,status='PROVED',whole_fiber=False,proved_support=branch,
                              axis=P,exact_exponents=expected)),flush=True)
        if not args.branch:
            present,_=BRANCHES[branch]
            covered.add((3 in present,5 in present))
    if not args.branch:
        assert covered=={(a,b) for a in (False,True) for b in (False,True)}
        print(json.dumps(dict(t=1,status='PROVED',whole_fiber=True,open_supports=[],
                              covered_supports=sorted(covered))),flush=True)


if __name__=='__main__':
    main()
