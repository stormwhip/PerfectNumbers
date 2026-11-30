"""Intersection of exact high-alpha domains, including internal/external q until a size threshold."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OtherEmitter import costq
from OtherFast import out,joint
from Emitter import *
from functools import cache
# Stop at 149: lower alpha is not in the claim. Internal q>T and c<=alpha; use maximum q^c overlap Z.
# q>=T, q<X? For any q^alpha term q<B^(1/alpha)<10^17 when alpha>=149, so uniform valuation cap via Hensel table.
def bound(e,qs):
    X=31**e;Z=(31*X-1)//30;L=X*Z;assert gcd(e+1,Z)==1 and all(Z%k for k in range(1+2*(e+1),R,2*(e+1)))
    H=10**17;rs=list(range(1,31));m=31
    for cap in range(1,40):
        rs=[x+m*(-((pow(x,30,m*31)-1)//m)*pow(30*pow(x,29,31),-1,31)%31) for x in rs];m*=31
        if m>H and all(r>H or r==1 for r in rs):break
    else:raise AssertionError
    assert H**149>B and X*10**(16*149)>2*B*31**cap*358
    # At q>T internal or external, use only X q^alpha sigma(q^alpha)/(2*31^u) |N.
    # Hence q<T on all a>=149 (not assuming exterior to infer q<T).
    ps=[q for q in range(5,1500,4) if all(q%d for d in range(2,isqrt(q)+1))]
    res={}
    for a in range(149,286,4):
        if L*1500**(2*a)<=2*B*31**cap*(a+1):continue
        ok=[]
        for q in ps:
            S=(q**(a+1)-1)//(q-1)//2;u=0
            if gcd(S,7*11*19)>1:continue
            while S%31==0:S//=31;u+=1
            if L*q**a*S>B:continue
            if q in (5,17):
                # q-1 power of 2. Distinct bases/units; ordinary r divisible residue 1 mod q.
                units=[]
                for z in range(1+2*q,20001,2*q):
                    if z in (7,11,19,31) or any(z%d==0 for d in range(2,isqrt(z)+1)):continue
                    inc=q-1
                    while z**inc<=20001**(q-1):units.append(z**inc);inc*=q
                if X*q**a*__import__('math').prod(sorted(units+[20001**(q-1)]*a)[:a])>B:continue
            if q<300:
                w,U=costq(q,285)
                if X*q**((w+1)*a)>B*U:continue
            if q in qs and (X*q**a)**10*(31**(e-u)*q**a)**19>B**10*joint(q):continue
            ok.append(q)
        res[a]=ok
    keep=[a for a in range(149,286,4) if res.get(a,[1])];top=max([145]+keep);print('final',e,top,'witnesses at upper edge',[(a,res.get(a)) for a in keep[-5:]],flush=True);return top
if __name__=='__main__':assert __debug__;qs=tuple(map(int,sys.argv[1:]));[bound(e,qs) for e in (456,466)]
