"""Finite top-height single-axis windows at Euler exponent 5."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import gzip,json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyAxisHigh import F,G,root,sg,BAN
from VerifyOrigin17Layer import lifts
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin61 import X,Y,D,P,S,B,prime,value
# Rebate.improved() already counts these two ordinary parents and children.
REBATED={138902479,104638903,14716545665249,325315045204823183}


def census():
    # We use the stronger frozen 39/20 ordinary supply bank for these windows.
    sys.path.insert(0,str(H.parent/'DualKeyBreakthrough2400/Theory'));from ReserveGrid import improved,getk
    u=improved();W=[];internal=[]
    for t,s,hs in ((P,S,(1,)),(S,P,())):
        for h in hs:
            m=t**h;M=2*m;q0=M-1
            assert q0>=61
            for j in range(1+(101 if s==S else 268)):
                z=s**j;yp=h*(t==P)+j*(s==P);ys=h*(t==S)+j*(s==S)
                k=(getk(u,268-yp,101-ys)+15)//16;assert 0<=k<=297
                g=B**40*2**(2*k)*(m*z)**78//F
                L=7*M
                rr=tuple((a+4*m*((r-a)*pow(4*m,-1,z)%z),4*m*z) for a in [q0] for r in lifts(s,j,6)) if j else [(q0,4*m)]
                for start,step in rr:
                    # Ban at 7 forces q=1 mod 7; exact CRT removes 6/7.
                    A=start+step*((1-start)*pow(step,-1,7)%7);K=step*7
                    for lo,hi,tax in [(q0,200196,1),(max(q0,200197),10**8,10**18),(max(q0,10**8+1),None,10**42)]:
                        if hi and lo>hi:continue
                        cap=g//tax**40
                        T=A+K*max(0,(lo-A+K-1)//K)
                        if hi and T>hi or T**175>cap:continue
                        U=root(cap,175);U=min(hi,U) if hi else U
                        E=root(cap,200)
                        assert (min(E,U)-T)//K<10**6,(t,h,j,T,U,E)
                        # For huge formal Hensel classes the smallest actual
                        # complete CRT root usually already exceeds this bound.
                        # If it does not, only possible internal bases are in D.
                        assert (U-T)//K<6_000_000,(t,h,j,T,U,E)
                        for q in range(T,U+1,K):
                            if gcd((q+1)//M,BAN*P*S)>1 or gcd(q,BAN*P*S)>1:continue
                            sig=sg(q,5)
                            if gcd(sig,BAN)>1 or value(sig,s)!=j or not prime(q):continue
                            assert value(sig,t)==h
                            if q>=10**11+1 and D%q==0:internal.append((q,yp,ys))
                            elif q<=E:W.append((q,yp,ys,k))
    assert not internal and len(W)==len({q for q,*a in W})
    return sorted(W)


def main():
    if not __debug__:raise SystemExit('Assertions required')
    Q=census();d=json.loads(gzip.decompress((H/'AxisFiveLastFactors.json.gz').read_bytes()));L=d['roots'];assert L.keys()=={str(q) for q,*z in Q}
    @cache
    def p(r):pocklington(r,d['cert'].get(str(r),[]));return True
    @cache
    def f(i,j):return F//(P**i*S**j)**78
    def walk(q,node,seen):
        r,tail,branches=node;assert r not in seen|REBATED and p(r) and gcd(r,X*D*q*BAN)==1
        seen.add(r);assert tail>=2 and tail%2==0
        live={e for e in range(2,tail,2) if gcd(sg(r,e),BAN)==1};assert live=={e for e,rs in branches} and len(live)==len(branches)
        prices=[N(r,tail)]
        for e,rs in branches:
            assert rs and sg(r,e)%prod(a[0] for a in rs)==0
            prices.append(N(r,e)*prod(walk(q,a,seen) for a in rs))
        return min(prices)
    T=B**40;least_n=least_d=None;left=[];trees=d['trees'];assert trees.keys()<=L.keys()
    for q,i,j,k in Q:
        R=L[str(q)];assert gcd(q,X*D)==1 and len(R)==len(set(R)) and sg(q,5)%prod(R)==0
        assert q not in REBATED and all(r not in REBATED and p(r) and gcd(r,q*X*D*BAN)==1 for r in R)
        tree=trees.get(str(q));seen=set()
        if tree is None:w=prod(N(r) for r in R)
        else:
            assert [a[0] for a in tree]==R
            w=prod(walk(q,a,seen) for a in tree)
        n=f(i,j)*q**200*w.numerator**2;den=2**(2*k)*w.denominator**2
        if n<=T*den:left.append(q);continue
        if least_n is None or n*least_d<least_n*den:least_n,least_d=n,den
    assert left==d['residual']
    print('PASS axis-five last census',len(Q),'closed',len(Q)-len(left),'left',left,'floor',(len(str(least_n//least_d))-1)//40,flush=True)

if __name__=='__main__':main()
