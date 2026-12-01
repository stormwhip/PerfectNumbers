"""Explore exact outside-source caps with explicit overlap on t."""
from Q12ExternalPaid import *
from math import prod

def cap_t(a,j,R):
    m=19**a*q**j
    def ok(t):
        p=2*m*t-1
        return X*Z*R*p*((2*p+2)//3)*t<=B
    l,h=0,ecap(a,j,R)+1
    while l+1<h:
        z=(l+h)//2
        if ok(z):l=z
        else:h=z
    return l

def fac(t):
    v=[]
    p=3
    while p*p<=t:
        if t%p==0:
            c=0
            while t%p==0:t//=p;c+=1
            v.append((p,c))
        p+=2
    if t>1:v.append((t,1))
    return v

def case(a,j,R,upper):
    m=19**a*q**j;u=ecap(a,j,R);pmax=cap_t(a,j,R);assert u==upper and u<R and q>u
    seen=Counter();still=[]
    ps=L.prime_list(100000);assert 2*m-1>ps[-1]
    sieve=bytearray(u+1)
    for p in ps:
        if 2*m%p:
            v=pow(2*m,-1,p)
            if v<=u:sieve[v::p]=b'\1'*((u-v)//p+1)
    for t in range(1,u+1,2):
        if t%19==0:continue
        if sieve[t]:seen['factor']+=1;continue
        pi=2*m*t-1
        if pow(2,pi-1,pi)!=1:seen['Fermat']+=1;continue
        ff=fac(t);assert prod(z**e for z,e in ff)==t and all(pc.prime64(z) for z,e in ff)
        t_even=prod(z**(e+e%2) for z,e in ff)
        if X*Z*R*pi*((2*pi+2)//3)*t_even<=B:
            still.append((t,'disjoint emitter'));continue
        for z,e in ff:
            strip=t_even//z**(e+e%2)
            lim=B//(X*Z*R*pi*strip);s=z**(e+e%2);h=e+e%2
            assert z<pi and h>=2
            while s<=lim:
                if (s*z-1)//(z-1)%pi==0:
                    still.append((t,z,h));break
                s*=z*z;h+=2
        seen['checked overlap']+=1
    return pmax,seen,still

if __name__=='__main__':
    for a in map(int,sys.argv[1:] or ['33','32','31']):
        R=R25+1;u=ecap(a,7,R);print(a,u,cap_t(a,7,R),flush=True)
        if u<=250000:print(case(a,7,R,u),flush=True)
