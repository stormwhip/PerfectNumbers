"""Bounded complete affine T/19/3 discount census, positive h1 branch.

Reusable census only: it does not close a branch unless a caller combines
all verified exact source columns and applies a strict size comparison.
"""
from functools import cache
from itertools import product
from math import gcd, lcm
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroMarket import P, Q, T, max_power, roots19


def crt(r,m,s,n):
    assert gcd(m,n)==1
    return r+m*((s-r)*pow(m,-1,n)%n)


@cache
def floor_root(n,k):
    hi=1<<((n.bit_length()+k-1)//k)
    # Newton iteration goes monotonically down from this strict upper bound.
    while hi>0:
        nxt=((k-1)*hi+n//hi**(k-1))//k
        if nxt>=hi:break
        hi=nxt
    assert hi**k<=n<(hi+1)**k
    return hi


def sieve_window(start,step,count,primes):
    """Erase only composite integers; preserve the prime itself in a row."""
    flags=bytearray(b'\x01')*count
    for p in primes:
        if step%p==0:
            if start%p==0:
                if start<=p and (p-start)%step==0 and (p-start)//step<count:
                    return (p,)
                return ()
            continue
        at=(-start*pow(step,-1,p))%p
        if at>=count:continue
        restore=start+at*step==p
        flags[at::p]=b'\x00'*((count-1-at)//p+1)
        if restore:flags[at]=1
    return (start+i*step for i,on in enumerate(flags) if on)


@cache
def sieve_primes():
    return P.sieve(257)


def census(cap,J,H,A,L,max_terms=150000):
    """Return (bases or None, diagnostic); None means unfinished, not empty."""
    assert __debug__ and cap>0 and 0<=J<=17 and 0<=H<=29 and A>=0 and L>=3
    assert 0<max_terms<=2_000_000 and P.O.owner_registry()(T) and P.O.owner_registry()(Q)
    hmax=max_power(cap,3)
    assert hmax+1<T
    ts=[d for d in range(3,hmax+2,2) if (T-1)%d==0]
    # b=0 permits all index values; b>0 splits the exact ramification.
    qm={0:[(1,1,(0,),0)]}
    for b in range(1,H+1):
        rows=[]
        if Q**b<=hmax+1:rows.append((Q**b,Q,(1,),1))
        for d in (3,9):
            k=d
            for r in range(b):
                if k>hmax+1:break
                rows.append((k,Q**(b-r),roots19(d,b-r),b-r));k*=Q
        qm[b]=rows
    asum=[a for a in range(A+1) if 3**a<=hmax+1]
    bases=set(); lifts=0; windows=0; previous=set(ts)
    for j in range(J+1):
        m=T**j
        tr=[]
        if not j:tr=[(1,(0,))]
        else:
            for d in sorted(previous):
                rs=P.roots(d,j)
                if min(rs)**(d-1)<=cap:tr.append((d,rs))
            previous={d for d,_ in tr}
        for (d,xs),b,a in product(tr,range(H+1),asum):
            if j==b==a==0:continue
            R2=(m*Q**b*L**a)**4
            for k,q,ys,s in qm[b]:
                u=lcm(d,k,3**a)-1
                if u<2 or u>hmax:continue
                assert u*s>=2*b and u>=2 and (not a or u>=2*a)
                bound=min(cap*cap,R2-1)
                n=m*q*(3 if a else 1)
                for x,y in product(xs,ys):
                    if x and (x.bit_length()-1)*2*u>=bound.bit_length():continue
                    r=crt(x,m,y,q)
                    if a:r=crt(r,m*q,1,3)
                    assert 0<=r<n
                    start=r+max(0,(3-r+n-1)//n)*n
                    if (start.bit_length()-1)*2*u>=bound.bit_length() or start**(2*u)>bound:continue
                    pcap=floor_root(bound,2*u)
                    assert (not a and pcap<n) or (a and pcap*3<=L*n)
                    ct=max(0,1+(pcap-start)//n)
                    if not ct:continue
                    windows+=1
                    lifts+=ct
                    if lifts>max_terms:return None,dict(windows=windows,terms=lifts,complete=False)
                    # Small windows avoid marking overhead; larger ones use
                    # an exact segmented congruence sieve, never declaring
                    # the survivors prime.
                    candidates=(range(start,pcap+1,n) if ct<12 else sieve_window(start,n,ct,sieve_primes()))
                    for p in candidates:
                        if p in bases or not P.possible(p,()):continue
                        if pow(2,p-1,p)==1:bases.add(p)
    return frozenset(bases),dict(windows=windows,terms=lifts,complete=True)


def sieve_control():
    """Check both step-divisibility and prime-itself restoration cases."""
    qs=(2,3,5,7,11,13)
    for s in range(3,39):
        for m in range(1,16):
            assert set(sieve_window(s,m,40,qs))=={
                n for n in range(s,s+40*m,m) if all(n==q or n%q for q in qs)}


if __name__=='__main__':
    sieve_control()
    print('exact affine sieve controls passed')
