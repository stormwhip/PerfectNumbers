"""Exact finite exclusion of high T-return valuations from the common h1 carrier."""
from math import gcd, isqrt
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H1Five import B, F, R, T, HERE, inputs
from LargeOrder import lift, factors


def verified_roots(d,j):
    m=T**j
    z=lift(T,d,j)
    ps=factors(d)
    assert len(z)==len(set(z))==sum(gcd(k,d)==1 for k in range(1,d+1))
    assert all(0<r<m and pow(r,d,m)==1 and all(pow(r,d//a,T)!=1 for a in ps) for r in z)
    return z


def run():
    assert __debug__
    X, D, Z, support, _ = inputs()
    assert Z%19 and Z%38==1 and Z%T and not support
    # A base q of odd order d modulo T has even input height >=d-1.
    # Since q>10^6, the raw cap B/X bounds the order without any
    # assumed Z factorization, and u+1<T prevents ramified returns.
    cap=B//X
    center=9
    assert cap.bit_length()+1<T and (T-1)%2==0
    ds=[]
    for d in range(3,cap.bit_length()+1,2):
        if (10**6+1)**(d-1)>cap:break
        if (T-1)%d==0:ds.append(d)
    report={}
    for j in (center,):
        m=T**j
        step=38*m
        assert gcd(m,38)==1
        m38=pow(m,-1,38)
        count=0
        for d in ds:
            qcap=power_root(cap,d-1)
            for r in verified_roots(d,j):
                c=Z*pow(r,-1,m)%m
                # Both a prime divisor and its cofactor are 1 modulo 38.
                # One of them is <=sqrt(Z); test the corresponding finite
                # progression. q itself can be bounded by the raw size.
                phases=((r,min(isqrt(Z),qcap)), (c,isqrt(Z)))
                for i,(w,bound) in enumerate(phases):
                    first=w+((1-w)*m38%38)*m
                    assert 0<first<step and first%38==1
                    for a in range(first,bound+1,step):
                        if i==0 and a==1:continue
                        # Cofactor 1 is legal (q=Z); use the exact test too.
                        # For this fixed carrier no progression reaches 1.
                        count+=1
                        assert Z%a!=0, (j,d,a)
        report[str(j)]=dict(residue_orders=len(ds),divisions=count)
    return dict(scope=[18,1,0],carrier_digits=len(str(Z)),no_prime_divisor_below=1000001,
                orders=ds,exact_tail_t_return=center-1,statistics=report)


def power_root(b,k):
    lo,hi=0,1<<((b.bit_length()+k-1)//k)
    while hi-lo>1:
        g=(lo+hi)//2
        if g**k<=b:lo=g
        else:hi=g
    return lo


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:
        assert z==json.loads((HERE/'H1CarrierTailReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
