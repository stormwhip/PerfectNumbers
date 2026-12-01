"""Exact remaining single-axis Euler census above exponent nine."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyAxis3229Nine import root,sg
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin61 import X,Y,D,P,S,B,prime,value
F=X**40*D**5*Y**78;G=B**40*2**594;BAN=7*11*19


def census():
    # X alone with q >= 61 excludes all larger exponents.
    assert X*61**2000>B
    # The inherited axis reserve excludes alpha >= 9 beyond heights 19 or 8:
    # already at the first omitted height the same monotone test excludes all.
    rows=[]
    for a in range(13,2000,4):
        E=a+1;ad=35*a;power=ad-78
        for p,s,limit in ((P,S,19),(S,P,8)):
            m0=p**(limit+1);q0=2*m0-1
            assert F*10**1680*q0**power>G*(m0*s*s*E*E)**78
        # At both axes even the loose high bound at q >= 61 increases with
        # alpha. Once it excludes all heights at one alpha, all later alpha
        # are excluded by the same (deliberately loose) upper bound.
        any_band=False
        for p,s,limit in ((P,S,19),(S,P,8)):
            for h in range(1,limit+1):
                m=p**h;q0=2*m-1
                C=G*(m*s*s*E)**78
                # At own axis v_p(sigma) = h+v_p(alpha+1).
                C*=p**(78*value(E,p))
                for lo,hi,tax in [(q0,200196,1),(max(q0,200197),10**8,10**18),(max(q0,10**8+1),None,10**42)]:
                    if hi and lo>hi:continue
                    n=C//(F*tax**40)
                    if lo**power>n:continue
                    any_band=True
                    cap=root(n,power);cap=min(cap,hi) if hi else cap
                    # All remaining bands in this campaign are below the roughness floor.
                    assert cap<10**11+1,(a,p,h,cap)
                    deg=40*a
                    # When the cross prime admits only orders 1 and 2 and s∤E,
                    # use the exact zero cross-flow rather than the Nielsen cap.
                    if gcd(E,s-1)==2 and E%s:
                        cap=min(cap,root(G*(m*p**value(E,p))**78//(F*tax**40),deg))
                        if cap<lo:continue
                    for k in range(1+2*max(0,(lo-q0+4*m-1)//(4*m)),(cap+1)//(2*m)+1,2):
                        if gcd(k,BAN*P*S)>1:continue
                        q=2*m*k-1
                        if gcd(q,BAN*P*S)>1 or not prime(q):continue
                        y=sg(q,a)
                        if gcd(y,BAN)>1:continue
                        i,j=value(y,P),value(y,S);assert i<=268 and j<=101
                        if F*tax**40*q**deg<=G*(P**i*S**j)**78:rows.append((a,p,h,q,i,j))
        if not any_band:
            # For later lengths the exponent rises by 140, while the two
            # return bounds add at most another factor ((E+4)/E)^156.
            # Use both own and crossed LTE under a single uniform E^2 anyway.
            if all(F*max(2*p**h-1,lo)**power*tax**40>G*(p**h*s*s*E*E)**78
                   for p,s,n in ((P,S,19),(S,P,8)) for h in range(1,n+1)
                   for lo,tax in [(61,1)]):
                assert 61**140>2**156
                break
    return sorted(rows)


def main():
    if not __debug__:raise SystemExit('Assertions required')
    rows=census();d=json.loads((H/'AxisHighFactors.json').read_bytes());r=d['roots'];assert r.keys()=={f'{a}:{q}' for a,p,h,q,i,j in rows}
    @cache
    def check(p):pocklington(p,d['cert'].get(str(p),[]));return True
    @cache
    def f(i,j):return X**40*D**5*(Y//(P**i*S**j))**78
    left=[];lowest=None;den=None;ban=BAN
    def walk(q,node,seen):
        p,tail,by=node
        assert p not in seen and check(p) and gcd(p,X*D*q*ban)==1;seen.add(p)
        assert tail>=2 and not tail%2
        h={e for e in range(2,tail,2) if gcd(sg(p,e),ban)==1};assert h=={e for e,L in by} and len(h)==len(by)
        R=[N(p,tail)]
        for e,L in by:
            assert L and sg(p,e)%prod(c[0] for c in L)==0
            R.append(N(p,e)*prod(walk(q,c,seen) for c in L))
        return min(R)
    for ix,(a,p,h,q,i,j) in enumerate(rows,1):
        k=f'{a}:{q}';L=r[k];assert gcd(q,X*D)==1 and sg(q,a)%prod(row[0] for row in L)==0
        seen=set();w=prod(walk(q,row,seen) for row in L);n=f(i,j)*q**(40*a)*w.numerator**2;dd=2**594*w.denominator**2
        if n<=G*w.denominator**2:left.append([a,p,h,q,i,j]);continue
        if lowest is None or n*den<lowest*dd:lowest,den=n,dd
        if ix%500==0:print('checked',ix,flush=True)
    assert left==d['residual']
    print('PASS exact higher-axis census',len(rows),'residual',left,'floor',(len(str(lowest//den))-1)//40,flush=True)

if __name__=='__main__':main()
