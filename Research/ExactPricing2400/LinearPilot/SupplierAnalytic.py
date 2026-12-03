"""Exact odd supplier multiplier/Hensel exclusion for the c=17 square bin."""
from Cofactor import F,v,need
from VerifyScaled31 import allowed_multipliers,ceil_div,lift_general
from hashlib import sha256
import json


def analytic_17(K,Q,scope=12_000_000):
    c=17;R=F.R;B=F.B
    cases=[]
    for h in range(c+1,6000,2):
        if R**h*Q*F.X>B:break
        for d in range(3,h+2,2):
            if (h+1)%d:continue
            e=F.phi(d)
            lo=max(R,v.iroot(Q-1,e))
            if lo**c*R**2>F.A or F.L*Q*K*R*lo**(h-c)>B:continue
            hi=min(v.iroot(B//(F.L*Q*K*R),h-c),v.iroot(F.A//R**2,c))
            cases.append((h,d,lo,hi))
    need(len(cases)==1 and cases[0][:2]==(28,29),'c=17 square source must be solely (28,29)')
    h,d,lo,hi=cases[0]
    need(Q>max(F.A,F.C) and 1<R<=lo<=hi and (R+1)**h<2*R**h and Q**5>B,'supplier size scope')
    maximum=((hi+1)**h-1)//Q
    need(1<=maximum<=scope and maximum+1<lo,'supplier multiplier replay scope')
    # Phi_d(r)=q*k; all nonexceptional factors of k are 1 mod 2d and
    # the prime d itself can occur only once. Since maximum<r−1,
    # r cannot divide (q+1)/2, as r|q+1 would imply k≡−1 mod r.
    # X q r^h and (q+1)/2 overlap only at the fixed 31/3229 rows.
    admitted=allowed_multipliers(maximum,d,True)
    witnesses=[]; floor=None
    for k in admitted:
        lower=max(lo,v.iroot(k*Q-1,h))
        if lower>hi:continue
        caps=[]
        for p in (31,3229):
            for n in range(120):
                m,roots=lift_general(p,n+1,d,k)
                if all(r+m*ceil_div(lower-r,m)>hi for r in roots):
                    caps.append(n);break
            else:raise ArithmeticError('incomplete Hensel cap')
        bill=F.X*Q**3*k//(4*31**caps[0]*3229**caps[1])
        need(bill>B,('insufficient analytic bill',k,caps))
        floor=(bill if floor is None else min(floor,bill))
        witnesses.append([k,*caps])
    need(floor is not None,'missing admitted supplier multiplier')
    return dict(excluded=True,cases=cases,multiplier_cap=maximum,admitted=len(admitted),used=len(witnesses),
                minimum_floor=len(str(floor))-1,sha256=sha256(json.dumps(witnesses,separators=(',',':')).encode('ascii')).hexdigest())
