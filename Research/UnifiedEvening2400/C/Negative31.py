"""Negative-class odd support in A cannot be repaired by small sources."""
from math import gcd,lcm,isqrt,prod
from functools import cache
import json
A=(31**269-1)//(30*3229);C=(3229**103-1)//3228;X=31**268*3229**102;B=10**2400;R=B//(X*A*C)

def primes(k):
    a=bytearray(b'\1')*(k+1);a[0]=a[1]=0
    for i in range(2,isqrt(k)+1):
        if a[i]:a[i*i::i]=b'\0'*((k-i*i)//i+1)
    return [i for i in range(2,k+1) if a[i]]
@cache
def exp_lcm(t):
    e=1
    for p in primes(t):
        v=p
        while v*p<=t:v*=p
        e*=v
    return e

def run(maxprime=10**5):
    assert A%3==2 and gcd(A,X*C)==1
    small=set(primes(1700))-{2,7,11,19,31}; pivots=set(small)
    for x in small:
        f=x*x+x+1
        if x%3==2 and gcd(f,133)==1:
            for p in primes(isqrt(f)):
                while f%p==0:f//=p
            if f>1700 and f!=3229:pivots.add(f)
    S=(set(primes(maxprime))|pivots)-{2,7,11,19,31,3229};assert all(x<10**8 for x in S)
    exceptions={};prods={}
    for z in sorted(S):
        assert (X*A*C)%z
        h=(R.bit_length()-1)//(z.bit_length()-1)+1
        while z**h>R:h-=1
        e=exp_lcm(h+1);t=pow(z,e,A)-1
        d=gcd(t,A)
        if d!=1:exceptions[z]=d
        prods[h+1]=prods.get(h+1,0)+1
    assert not exceptions,exceptions
    return dict(sieve_bound=maxprime,count=len(S),pivots=len(pivots),extra_large_pivots=sorted(x for x in pivots if x>maxprime),max_L=max(prods),min_L=min(prods),exceptions=exceptions)
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
