"""Segmented sieve for every admissible small prime in two unfactored blocks."""
from math import isqrt,gcd
from time import perf_counter
import argparse

def primes(n):
    a=bytearray(b'\1')*(n+1);a[:2]=b'\0\0'
    for i in range(2,isqrt(n)+1):
        if a[i]: a[i*i::i]=bytes((n-i*i)//i+1)
    return [i for i,v in enumerate(a) if v]

def check(Z,ell,limit):
    T=2*ell; n=(limit-1)//T; stride=2**20
    assert Z%ell and Z%2
    offsets=[(p,(-pow(T,-1,p))%p) for p in primes(isqrt(limit)) if gcd(p,T)==1];tested=0
    for lo in range(1,n+1,stride):
        hi=min(lo+stride,n+1); arr=bytearray(b'\1')*(hi-lo)
        for p,j in offsets:
            # eliminate proper multiples of p, never p itself
            beg=max(lo,(p*p-1+T-1)//T); k=beg+(j-beg)%p
            if k<hi:arr[k-lo::p]=bytes(1+(hi-k-1)//p)
        idx=arr.find(1)
        while idx>=0:
            r=1+T*(lo+idx); assert Z%r, (ell,r); tested+=1;idx=arr.find(1,idx+1)
    return tested

if __name__=='__main__':
    assert __debug__; ap=argparse.ArgumentParser();ap.add_argument('a',type=int,nargs='?',default=10**10);ap.add_argument('c',type=int,nargs='?',default=10**10);args=ap.parse_args();t=perf_counter()
    for z,ell,lim in [((31**269-1)//(30*3229),269,args.a),((3229**103-1)//3228,103,args.c)]:
        if lim:print(ell,lim,check(z,ell,lim),'primes checked',round(perf_counter()-t,2),'seconds',flush=True)
