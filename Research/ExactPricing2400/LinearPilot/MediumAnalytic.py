"""Exact conditional closure of a square bin via its sole prime-order supplier."""
from Cofactor import F,v,need
from VerifyScaled31 import allowed_multipliers,ceil_div,lift_general
from hashlib import sha256
import json
from SmallBudget import prime,BAN,P,S


def scope(K,Q,R,c):
    candidates=[]
    for h in range(c+1,6000,2):
        if R**h*Q*F.X>F.B:break
        for d in range(3,h+2,2):
            if (h+1)%d:continue
            e=F.phi(d)
            lo=max(R,v.iroot(Q-1,e))
            hi=min(v.iroot(F.B//(F.L*Q*K*R),h-c),v.iroot(F.A//R**2,c))
            if lo<=hi:candidates.append((h,d,lo,hi))
    return candidates


def square(K,Q,R,c,multiplier_limit=12_000_000):
    cases=scope(K,Q,R,c)
    need(c%2 and len(cases)==1,'expected sole square supplier')
    h,d,lo,hi=cases[0]
    need(prime(d) and h==d-1 and Q>max(F.A,F.C) and Q**5>F.B and (R+1)**h<2*R**h,'supplier scope')
    cap=((hi+1)**h-1)//Q
    need(1<=cap<=multiplier_limit and cap+1<lo,'multiplier budget or r overlap')
    admitted=allowed_multipliers(cap,d,d not in BAN)
    witnesses=[];best=None
    for k in admitted:
        lower=max(lo,v.iroot(k*Q-1,h))
        if lower>hi:continue
        caps=[]
        for p in (P,S):
            need(p!=d and (p-1)%d!=0 and k%p!=0,'target divides a supplier multiplier')
            for n in range(300):
                modulus,roots=lift_general(p,n+1,d,k)
                if all(r+modulus*ceil_div(lower-r,modulus)>hi for r in roots):
                    caps.append(n);break
            else:raise ArithmeticError('incomplete Hensel cap')
        if len(caps)!=2:continue
        bill=F.X*Q**3*k//(4*P**caps[0]*S**caps[1])
        need(bill>=F.B,('insufficient analytic bill',k,caps))
        best=bill if best is None else min(best,bill)
        witnesses.append([k,*caps])
    need(best is not None,'empty multiplier receipt')
    return dict(excluded=True,method='supplier-lcm',cases=cases,multiplier_cap=cap,admitted=len(admitted),used=len(witnesses),floor=len(str(best))-1,
                digest=sha256(json.dumps(witnesses,separators=(',',':')).encode('ascii')).hexdigest())
