"""Joint high-witness + compulsory output budget. No factoring of large emitters."""
import json,sys,contextlib,io,math
from pathlib import Path
HERE=Path(__file__).resolve().parent; OL=HERE.parents[2]/'AstraFinalAfternoon2400'/'Overnight312'
sys.path[:0]=[str(HERE),str(OL)];from Internal import get,B
from Candidates import build_table,Chains,primes_upto,BAN
from math import prod,gcd,lcm,isqrt

def ords(z,p):
    if z%p==0:return (0,1)
    o=p-1;n=o
    for v in range(2,isqrt(n)+1):
        if n%v:continue
        while n%v==0:n//=v
        while o%v==0 and pow(z,o//v,p)==1:o//=v
    if n>1:
        while o%n==0 and pow(z,o//n,p)==1:o//=n
    assert pow(z,o,p)==1
    if o==1:return (o,0)
    a=1;v=p*p
    while pow(z,o,v)==1:v*=p;a+=1
    return (o,a)
def v(n,p):
    a=0
    while n%p==0:a+=1;n//=p
    return a

def val(pair,z,k):
    o,j=pair
    if not o or k%o:return 0
    return j+v(k,z)

def run(h):
    p,X,D=get(h);q=797161;S=build_table(1200,(3,p),set(Chains.main()['nodes401']))['S']; P=primes_upto(1200); old=[];new=[]; pairs={};stat={}
    A=1093**2;Eden=p*p;d=h-1
    assert D%2 and len(S)==257 and X%q==0
    for z in sorted(S):
        assert D%z and X%z # smaller than roughness, independently tested
        # no small witness supplies p except a single special order-3 root; others possible only at big exponents.
        ods={u:ords(z,u) for u in set(BAN)|{3,p,q}};base=X;original=[];surv=[];rpow=1
        for e in range(2,5100,2):
            rpow*=z*z
            if X*D*rpow>B:break
            if e<4:continue
            k=e+1
            if any(val(ods[u],u,k) for u in (*BAN,q)):continue
            a=val(ods[p],p,k);b=val(ods[3],3,k)
            if a>d or b>12:continue
            original.append(e)
            # X,D emitted by fixed rows, S from actual high row. Repeated outside target valuations add.
            N=(rpow*z-1)//(z-1);H=N//(p**a*3**b)
            assert gcd(H,3*p*q*z)==1
            # sqrt normalization: at least HK, where known odd multiplicities of H*D identified.
            # avoid expensive large factoring: only proved small primes via genuine trial.
            fixed=X*rpow; rem=B//fixed;Y=D*H
            if Y>rem:continue
            # Remaining p units other than the z-row. Reserve the old ordinary tariff once.
            if fixed*A*p**(2*(d-a))>B*Eden:continue
            # Also force enough z-inflow from OTHER components. No target repeated; full common support handled by max.
            if fixed*max(Y, z**e//2)>B:continue
            ker=1
            for u in P:
                if Y%u==0 and v(Y,u)%2:ker*=u
            if fixed*Y*ker>B:continue
            surv.append(e)
        assert original and surv
        old+= [(z,e) for e in original]; new+= [(z,e) for e in surv]; pairs[z]=(original[-1],surv[-1]);stat[z]=surv
    print(h,'pairs local',len(old),'now',len(new),'max exponent old,new',max(e for z,e in old),max(e for z,e in new),'all 257 allow 36?',all(36 in k for k in stat.values()),'sample',[(z,pairs[z]) for z in (5,17,1093,8715961)],flush=True)
    return stat
if __name__=='__main__':
    for h in (102,108):run(h)
