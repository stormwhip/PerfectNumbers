"""Real combined flow to 5 and terminal P; no need to enumerate joint cubic roots because the 5-adic target occurs only as a LENGTH shift."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *

def run(h):
    P=398581;rr=((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);assert vp(S,5)==0
    # If 5|e+1, r==1 mod5 and h>=4 or 3*5-1 when o=3. For any k=v5(e+1), pay 4k units of 5 using r^(4k), independent of primitive order o_P !=5, or when same order 5 instead use r^(o-1) for P and remove 4 from the 5 tariff. Handle possible coincident o=5/15/.. via complete small-exponent direct tests on all true ordinary rows.
    # For simultaneous supply, r^h>=P^(2u) *5^(4k)/U. If h>=6 and weighted deficit, either r^h<P^(6u) or r^h<5^(6k). Second impossible unless tiny r; 5|e+1 & r=1 mod5 implies r>=41 under bans (r>=11 suffices at h>=4k) and 11^4>5^6; k>=1. Thus enumerate only P-suppliers with h>=6 and h<6u log(P)/log(r). For h=2 only P cubic; h=4 only P 5th roots; same-order5 common case includes its extra 5 unit. Its primitive weight is 2 (not 6); r^4<P^(2u)*5^4 gives r<5 sqrt(P^u), at most first two reps when P>=398581. No small typology for h<6 omitted.
    cap=h-1;U={};mx=(B//X).bit_length();assert 5**6<31**4 and 11 in BAN and P>mx+1
    def add(r,e,u):
        if r<5 or r%2==0 or r in (3,5,1093,P,*BAN):return
        k=vp(e+1,5) if r%5==1 else 0;lim=P**(2*u)*5**(4*k);mass=r**e
        if mass>=lim or X*D*(mass//gcd(mass,D))>B or any(r!=t and r%t==0 for t in SMALL):return
        if any(exact_supply(r,e,t,0)>0 for t in BAN) or pow(2,r-1,r)!=1:return
        U[r]=max(U.get(r,F(1)),F(lim,mass))
    for o in divisors(P-1):
        if o<3 or not o%2 or o>=mx+2 or (5 .bit_length()-1)*(o-1)>=(6*cap)*P.bit_length() or 5**(o-1)>=P**(6*cap):continue
        e0=o-1;budget=B//X;dep=min(cap,5+2*budget.bit_length()//((P.bit_length()-1)*e0));
        while dep<cap and any((r.bit_length()-1)*e0<budget.bit_length() and r**e0<=budget for r in root_levels(P,o,dep)[-1][-1]):dep=min(cap,dep+2)
        for j,m,rs in root_levels(P,o,dep):
            for r in rs:
                for e in range(e0,mx+1,2*o):
                    if (max(5,r).bit_length()-1)*e>=budget.bit_length():break
                    if e<6:lim=m**2*(5**4 if e==4 else 1)
                    else:lim=m**6
                    if not less(max(r,5),e,min(budget+1,lim)):
                        if e<6:continue
                        break
                    t=r
                    while less(t,e,min(budget+1,lim)):
                        add(t,e,j);t+=m
    loss=prod(U.values(),start=F(1));print('joint genuine euler5 Ufloor',floor10(loss),'bases',len(U),flush=True)
    Amax=0
    for a in range(1,2001,4):
        if gcd(sig(5,a)//2,prod(BAN))!=1:continue
        vv=vp(sig(5,a),P)
        if X*5**(5*a)*P**(2*(cap-vv))<=B*loss:Amax=a
    print('Euler5 height cap',h,Amax,flush=True);return Amax
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run(int(sys.argv[1]))
