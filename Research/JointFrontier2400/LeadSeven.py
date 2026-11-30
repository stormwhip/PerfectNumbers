"""Discovery only: cheap factors of Euler geometric sums on the 7:906 layer."""
from math import gcd, prod
from sympy import primerange
B=10**55
A=(7**907-1)//6

def sigma(p,h): return (p**(h+1)-1)//(p-1)
def v7(n):
    e=0
    while n%7==0: e+=1;n//=7
    return e

def scan(h,limit):
    primes=list(primerange(3,200000)); live=[]; tests=0
    for q in primerange(5,limit):
        if q%4!=1: continue
        S=sigma(q,h); u=v7(S)
        if q**h>B*7**(2*u): continue
        tests+=1
        if S%19==0 or (S*q)%15==0:continue
        fs=[p for p in primes if p!=7 and S%p==0 and A%p!=0]; k=prod(fs); d=sum(v7(p*p+p+1) for p in fs if p%7 in (2,4));
        if q**h*k*k>B*7**(2*(d+u)):continue
        live.append((q,fs))
    print(h,tests,len(live),live)
if __name__=='__main__':scan(21,800)
