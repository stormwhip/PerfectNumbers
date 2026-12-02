"""Exact possible outside-emitter budgets with potential overlap of t and r."""
from Q12External import *
from VerifyQ12PrimeExtension import R25
from collections import Counter


def ecap(a,j,rough):
    m=19**a*q**j;lo=1;hi=1
    def f(t):
        ell=2*m*t-1
        return X*Z*ell*((2*ell+2)//3)*rough
    while f(hi)<=B:hi*=2
    lo=0
    while lo+1<hi:
        mid=(lo+hi)//2
        if f(mid)<=B:lo=mid
        else:hi=mid
    return lo


def exact_t(a,j,u,rough):
    m=19**a*q**j;out=[];approx=Counter()
    for t in range(1,u+1,2):
        if gcd(t,19*q)!=1:continue
        pi=2*m*t-1
        if pow(2,pi-1,pi)!=1:approx['Fermat']+=1;continue
        out.append(t)
    return out,dict(approx)

if __name__=='__main__':
    from collections import Counter
    r=R25+1
    for a in range(36,31,-1):
        u=ecap(a,7,r);t=exact_t(a,7,u,r) if u<=10000 else 'untried'
        print(a,u,t,flush=True)
