"""Dependency-free segmented residue sieve for the h=4 emitter; census, not closure."""
from hashlib import sha256
from math import gcd,isqrt
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN
from Tail import D,X,W,iroot,phi
from Band40Count import first
from PureTail import mr_witness


def primes_upto(n):
    a=bytearray(b'\x01')*(n+1)
    a[:2]=b'\0\0'
    for p in range(2,isqrt(n)+1):
        if a[p]:a[p*p::p]=b'\0'*((n-p*p)//p+1)
    return [p for p in range(2,n+1) if a[p]]


def roots5(p):
    if p==5:return (1,)
    assert p%10==1
    # A nontrivial fifth root generates the entire order-five subgroup.
    u=next(u for a in range(2,p) if (u:=pow(a,(p-1)//5,p))!=1)
    r=tuple(pow(u,k,p) for k in range(1,5))
    assert len(set(r))==4 and all(phi(5,z)%p==0 for z in r)
    return r


def polynomial(r):return (((r+1)*r+1)*r+1)*r+1


def rows(lower,upper,block=100000):
    assert 10**24<=lower<upper<=2*10**25 and block>0
    hi=min(10**8,iroot(W//lower,4))
    lo=first(3,hi+1,lambda r:polynomial(r)>=lower)
    m=polynomial(hi)//lower
    # Full output is q times a cofactor ≤ m, allowing a monotone upper trim.
    hi=first(lo,hi+1,lambda r:polynomial(r)>=m*upper)-1
    assert 0<m<lower
    primes=primes_upto(max(m,isqrt(hi)))
    roots=[(p,roots5(p)) for p in primes if p<=m and gcd(p,BAN)==1 and (p==5 or p%10==1)]
    for start in range(lo,hi+1,block):
        stop=min(hi+1,start+block)
        owners=bytearray(b'\x01')*(stop-start)
        for p in primes:
            if p*p>=stop:break
            off=max(p*p,((start+p-1)//p)*p)-start
            if off<len(owners):owners[off::p]=b'\0'*((len(owners)-1-off)//p+1)
        rem=[polynomial(start+i) if yes else 0 for i,yes in enumerate(owners)]
        for p,rr in roots:
            for z in rr:
                for i in range((z-start)%p,stop-start,p):
                    q=rem[i]
                    if not q:continue
                    assert q%p==0
                    while q%p==0:q//=p
                    rem[i]=q
        for i,q in enumerate(rem):
            r=start+i
            if not (lower<=q<upper and q%4==1 and q*r**4<=W):continue
            out=polynomial(r)
            if q==out:assert out==phi(5,r)
            assert out%q==0
            if out//q>m or gcd(r*out*(q+1),BAN)>1 or gcd(q,D*X)>1:continue
            yield r,q,out//q


def main():
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument('--lower',type=int,default=10**24)
    p.add_argument('--upper',type=int,default=2*10**25);p.add_argument('--block',type=int,default=100000)
    p.add_argument('--print-survivors',action='store_true');x=p.parse_args()
    h=sha256();counts={}
    for r,q,m in rows(x.lower,x.upper,x.block):
        a=counts.setdefault(m,[0,0]);a[0]+=1
        if any(mr_witness(q,t) for t in range(2,38)):continue
        a[1]+=1;line=f'{r},{q},{m}\n';h.update(line.encode('ascii'))
        if x.print_survivors:print(line,end='')
    print(json.dumps(dict(lower=x.lower,upper=x.upper,scoped=sum(a[0] for a in counts.values()),
          survivors=sum(a[1] for a in counts.values()),cofactors=len(counts),survivor_sha256=h.hexdigest()),sort_keys=True))

if __name__=='__main__':main()
