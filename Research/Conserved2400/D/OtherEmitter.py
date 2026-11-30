"""Other canonical root 31 keys: first power Euler, whole i coordinates, one parent only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Emitter import *
from fractions import Fraction as F
# For r inside Z, c=v_r(Z), r^c<=Z/R (Z not a prime power) and outside small bill K>1e56.
# N >= L q r^(h-c) K, h>=2, sigma(r^h)>q. For r outside, N>=Lqr^h.
# These only become useful when q above about 10^850; high i old cuts lower than this.
# Instead full row X Z q^a sigma(q^a)/(2*31^u) and small K, do not multiply blindly:
# if q<=T Euler treated separately; if high alpha and q small use two outputs with q known,
# plus exact component inputs of primes <=T forced by additional row (excluding fixed columns).
from functools import cache
from Joint import lifts
@cache
def costq(q,cap):
    odds=[o for o in range(3,q,2) if (q-1)%o==0];w=min([o-1 for o in odds]+[q-1]);w=min(w,6);loss={}
    # Each actual row has a single nontrivial order and single positive depth. LTE shifts paid by surplus length.
    # q<=1499, b<=cap; if 3^(o-1) already >= q^(w*cap), skip order.
    assert 3**(q-1)>=q**w
    for o in odds:
        if 3**(o-1)>=q**(w*cap):continue
        # enumerate y bound directly for large orders
        top=root(q**(w*cap)-1,o-1)
        def add(z,M):
            if z<3 or z%2==0 or z in (7,11,19,31,q) or (z.bit_length()-1)*(o-1)>=M.bit_length()*w:return
            f=F(M**w,z**(o-1))
            if f>1 and pow(2,z-1,z)==1:loss[z]=max(loss.get(z,1),f)
        if top<100000:
            for z in range(3,top+1,2):
                if pow(z,o,q)!=1 or any(pow(z,d,q)==1 for d in range(1,o) if o%d==0):continue
                M=1
                for v in range(1,cap+1):
                    if pow(z,o,M*q)!=1:break
                    M*=q
                add(z,M)
        else:
            for M,rs in lifts(q,o,cap):
                for z in rs:add(z,M)
    u=__import__('math').prod(loss.values());return w,-(-u.numerator//u.denominator)

def run(e):
    Z0=(31**(e+1)-1)//30;L=31**e*Z0;aold={456:357,466:345}[e];res={};ps=[q for q in range(5,1500,4) if all(q%k for k in range(2,isqrt(q)+1))]
    assert gcd(e+1,Z0)==1 and all(Z0%k for k in range(1+2*(e+1),10**8+1,2*(e+1))) and all(Z0%q for q in ps)
    r=list(range(1,31));m=31
    for cap in range(1,20):
        r=[x+m*(-((pow(x,30,31*m)-1)//m)*pow(30*pow(x,29,31),-1,31)%31) for x in r];m*=31
        if m>10**8 and all(x>10**8 or x==1 for x in r):break
    else:raise AssertionError
    for a in range(201,aold+1,4):
        # q>=1500 impossible from q^a <= B/L for exterior? for a=201 nope; instead use actual q bound for known range.
        if (10**8)**a*31**e<=B:continue # cannot presume q exterior before q bound
        # For q>=1500, largest q<1e8. v31(sigma(q^a))<=v31(q^30-1)+v31(a+1).
        # Simple Hensel height for q<1e8: 31^b|q^30-1 implies b<=caps from exhaustive residues.
        if L*1500**(2*a)<=2*B*31**cap*(a+1):continue
        ok=[]
        for q in ps:
            if q in (5,17):
                # Fermat primes: all ordinary z supplying q are 1 mod q; z>q. Count distinct units exactly.
                # At k=1, optimize by individual base; remaining j priced at next cheapest powers.
                units=[]
                for z in range(1+2*q,20001,2*q):
                    if z in (31,7,11,19) or any(z%d==0 for d in range(2,isqrt(z)+1)):continue
                    inc=q-1
                    while (val:=z**inc)<=20001**(q-1):units.append(val);inc*=q
                units+= [20001**(q-1)]*a
                if 31**e*q**a*__import__('math').prod(sorted(units)[:a])>B:continue
            w=q**a;out=(q*w-1)//(q-1)//2
            if gcd(out,7*11*19)>1:continue
            while out%31==0:out//=31
            if L*w*out>B:continue
            if q<=97:
                assert Z0%q and q!=31
                wgt,loss=costq(q,357)
                if 31**e*q**((1+wgt)*a)>B*loss:continue
            ok.append(q)
        res[a]=ok
    last=max([a for a in range(201,aold+1,4) if res.get(a,[1])]+[197]);print(e,[(a,p) for a,p in res.items() if p][-15:], 'largest retained',last,'rows',len(res));return last
if __name__=='__main__':assert __debug__;run(456);run(466)
