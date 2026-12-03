"""Historical net premium minus one chosen small ordinary owner: exact relaxed census."""
from bisect import bisect_left
from math import gcd
from fractions import Fraction as F
from functools import cache
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'Conserved2400'/'D'))
import Premium as H
Z=H.Z


def run(K, exc, qmin=1, nodecap=2_000_000, scan_limit=100_000):
    cap=10**K; nodes=0; fixed=Z.fixed; forbid=Z.forbid
    assert 100_000<=scan_limit<Z.T
    sentinel=scan_limit+1
    qlist=tuple(r for r in range(3,scan_limit+1,2) if Z.sieve[r] and r not in fixed|forbid)
    pi=sorted(exc)
    tails=[F(1)]*(len(pi)+1)
    for i in reversed(range(len(pi))):tails[i]=tails[i+1]*F(pi[i],pi[i]-1)
    @cache
    def max_paid_slots(r,bill):
        x=bill;k=0
        while x*r<=cap:
            x*=r;k+=1
        return k
    @cache
    def first_emitting_exponent(r):
        # Necessarily sigma(r^h)>=qmin. Larger length raises abundancy, so
        # this is also an exact independent lower bound for overabundance.
        h=2
        while (r**(h+1)-1)//(r-1)<qmin:
            h+=2
        return h
    def dfs(known,need,bill,ab,minimum,free):
        nonlocal nodes
        nodes+=1
        if nodes>nodecap:
            raise RuntimeError(('resource cap', nodes,K))
        # The free row used an abundance upper bound. Its actual exponent
        # is even and >=2, so refund the relaxation before testing overabundance.
        if not free:
            if ab>=2:return
        else:
            h=first_emitting_exponent(free)
            if ab*F(free**(h+1)-1,free**(h+1))>=2:return
        pending=sorted(set(need)-known.keys()-fixed)
        if any(t<minimum for t in pending) or set(need)&forbid:return
        if any(k>known[t] for t,k in need.items() if t in known and t!=free) or any(need.get(t,0)>n for t,n in Z.caps.items()):return
        if pending:
            rs=(max(pending),); forced=True
        else:
            if ab*Z.tail>=2:
                raise ArithmeticError(('open charged budget',K,dict(known),free,nodes,str(bill)))
            # Compute a single exact monotone cutoff in candidate size rather
            # than recomputing the expensive rational envelope at every prime.
            lower=max(3,minimum); upper=sentinel
            def may(r):
                k=max_paid_slots(r,bill)+int(not free)
                return ab*Z.tail*F(r,r-1)**k*tails[bisect_left(pi,r)]>=2
            assert not may(upper),('free scan exhausted',K,nodes,minimum,free)
            while lower<upper:
                m=(lower+upper)//2
                if may(m):lower=m+1
                else:upper=m
            rs=qlist[bisect_left(qlist,minimum):bisect_left(qlist,lower)];forced=False
        for r in rs:
            if not forced and r in known:
                continue
            after=minimum if forced else r+1
            if not free:
                # Unpaid actual ordinary row, abundance relaxed to its open limit,
                # all its output children suppressed, and all demands accepted.
                dfs({**known,r:0},need,bill,ab*F(r,r-1),after,r)
            h=max(2,2*((need.get(r,0)+1)//2)); stop=max(exc.get(r,{}),default=0)
            while h<=stop or bill*r**(h//2)<=cap:
                add=H.cost(r,h)
                if bill*add<=cap:
                    out,f=Z.children(r,h); ds=need.copy()
                    for t,k in out.items():ds[t]=ds.get(t,0)+k
                    dfs({**known,r:h},ds,bill*add,ab*f,after,free)
                h+=2
    dfs({}, {},F(1),Z.I,3,0)
    return nodes

def bounds(K):
    sys.path.insert(0,str(HERE.parent))
    from VerifyMixedReserve import A,B,C,D,P,R,S,X,iroot
    from Summary import banks,getk
    raw=(getk(banks(39,20),268,101)+15)//16
    assert raw==297
    Y=P**268*S**101
    F0=X**40*D**5*Y**78
    right=B**40*2**(2*raw)*3**40
    old=1571667106210709147465544288920934815352
    caps={}
    for i,j in ((0,0),(1,0),(2,0),(0,1),(0,2)):
        M=P**i*S**j; den=F0*2**40*10**(40*K)
        caps[f'{i},{j}']=[str(iroot(right*M**78*m**38//den,80)) for m in (1,10**10)]
    assert int(caps['0,0'][0])<old and gcd(D,X)==1 and R>10**8
    return caps


if __name__=='__main__':
    assert __debug__
    exc=H.bank()
    assert len(exc)==1203 and sum(len(v) for v in exc.values())==1204
    if len(sys.argv)>1:
        qmin=int(sys.argv[1]); ks=map(int,sys.argv[2:])
        for K in ks:
            print(json.dumps(dict(K=K,qmin=qmin,nodes=run(K,exc,qmin))),flush=True)
    else:
        cases=((12,1,509,100_000),(30,10**8+1,41507,1_000_000))
        for K,qmin,expected,scan_limit in cases:
            nodes=run(K,exc,qmin,scan_limit=scan_limit)
            assert nodes==expected,(K,nodes)
            print(json.dumps(dict(K=K,qmin=qmin,nodes=nodes)),flush=True)
        print(json.dumps(dict(cap_at_true_emitter_return_1_and_1e10=bounds(cases[-1][0])),sort_keys=True),flush=True)
