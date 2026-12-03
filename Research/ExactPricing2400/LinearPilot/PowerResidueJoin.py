"""Exact y-direction CRT join with a prime-power image modulus (opt-in only)."""
import sys
from bisect import bisect_left,bisect_right
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cofactor import F,need
from SmallBudget import prime


def allowed_power(Z,c,a,p,k=2):
    """Exact y projection on units modulo p^k via their cyclic image."""
    need(type(p) is int and 2<p<256 and prime(p) and gcd(Z,p)==1 and type(k) is int and 1<=k<=12,
         'prime-power scope')
    m=p**k;need(m<=100_000,'prime-power enumeration cap')
    phi=(p-1)*p**(k-1);e=phi//gcd(c,phi)
    return [y for y in range(1,m) if y%p and pow(Z*pow(y,-a,m)%m,e,m)==1]


def join_power(Z,ell,a,c,lo,hi,p,k=2,cap=100_000_000,list_cap=16_000_000):
    # The caller must establish that all prime divisors of Z are 1 mod 2*ell;
    # their products (including composite values of y) then share the residue.
    need(lo>max(2*ell,p) and lo<=hi and a>0 and c>0 and p!=ell,'invalid cofactor scope')
    m0=p**k
    cand=allowed_power(Z,c,a,p,k)
    need(cand and len(cand)<(p-1)*p**(k-1),'empty or vacuous prime-power filter')
    opts=[(m0,cand)]
    for t in F.P:
        if t in (ell,p) or Z%t==0:continue
        d=gcd(t-1,c)
        if d<=1:continue
        part=[x for x in range(1,t) if pow(Z*pow(x,-a,t)%t,(t-1)//d,t)==1]
        if not part:return dict(excluded=True,candidates=0,tested=0,groups=[],extra=[t])
        if len(part)<t-1:opts.append((t,part))
    g=[[(2*ell,[1])],[]];size=[1,1];m=2*ell;width=hi-lo+1
    while opts:
        choices=[(max(size[1-i],size[i]*len(v))+prod(size)*len(v)*width//(m*t),t,i,v)
                 for t,v in opts for i in range(2) if size[i]*len(v)<=list_cap]
        if not choices:break
        score,t,i,vs=min(choices)
        if m>hi and score>=max(size)+prod(size)*width//m:break
        need(gcd(m,t)==1,'overlapping moduli')
        g[i].append((t,vs));size[i]*=len(vs);m*=t;opts.remove((t,vs))
    projected=prod(size)*width//m
    meta=dict(projected_pairs=projected,groups=[[t for t,_ in group] for group in g],sizes=size,power_modulus=m0)
    need(any(m0 in ls for ls in meta['groups']),'prime-power filter not used in primary groups')
    if cap<0:return meta
    need(projected<=cap and m>hi and g[1],'resource cap or inadequate CRT range')
    def make(group):
        M=1;rs=[0]
        for t,vs in group:
            inv=pow(M,-1,t);rs=[r+M*((v-r)*inv%t) for r in rs for v in vs];M*=t
        return M,rs
    xmod,xs=make(g[0]);ymod,ys=make(g[1]);need(xmod*ymod==m,'bad CRT factors')
    xm=ymod*pow(ymod,-1,xmod);ym=xmod*pow(xmod,-1,ymod)
    yy=sorted(y*ym%m for y in ys)
    from fractions import Fraction
    extra=[(t,set(vs)) for t,vs in sorted(opts,key=lambda x:Fraction(len(x[1]),x[0]))[:10]]
    candidates=tested=0
    for x in xs:
        x=x*xm%m
        for w in (0,m):
            first=bisect_left(yy,lo+w-x);end=bisect_right(yy,hi+w-x)
            candidates+=end-first
            need(candidates<=cap,'actual primary cap exceeded')
            for j in range(first,end):
                y=x+yy[j]-w
                if any(y%t not in vs for t,vs in extra):continue
                tested+=1
                need(Z%y**a!=0,('divisor witness, not excluded',y))
    return dict(meta,excluded=True,candidates=candidates,tested=tested,extra=[t for t,_ in extra])


if __name__=='__main__':
    from OwnerBandPlan import R,BOTH_R,windows
    allowed=allowed_power(F.A,11,1,11)
    assert allowed==[4,12,13,36,39,82,85,108,109,117]
    assert 0 not in allowed and 11 not in allowed and 1 not in allowed
    for p in (3,5,11,23):
        for k in (1,2,3):
            m=p**k
            for c,a in ((11,1),(23,2),(6,3)):
                image={pow(x,c,m) for x in range(1,m) if x%p}
                expect=[y for y in range(1,m) if y%p and 2*pow(y,-a,m)%m in image]
                assert allowed_power(2,c,a,p,k)==expect
    for k in (2,3,4):
        assert {y%121 for y in allowed_power(F.A,11,1,11,k)}==set(allowed)
    # Both synthetic Z satisfy the required divisor progression 1 mod 6.
    assert join_power(7**11,3,1,11,12,100_000,11)['excluded']
    try:join_power(7**11*13,3,1,11,12,100_000,11)
    except ValueError as ex:assert ex.args==(('divisor witness, not excluded',13),)
    else:raise AssertionError('known divisor missed')
    print('PASS exact cyclic images, wrong residue and zero rejected, known divisor hit and miss')
    F.R=R
    for q,k in ((545,132),(544,136),(543,140)):
        Q=10**q;K=10**k*BOTH_R//R;U=windows(K,Q)[269,11,1]
        print(q,k,join_power(F.A,269,1,11,R,U,11,cap=-1))
