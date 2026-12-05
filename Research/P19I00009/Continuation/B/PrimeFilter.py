"""Offline deterministic composite rejection for pricing rebate scans.

A pass is not used to prove primality. Every prime passes every test below.
Montgomery arithmetic is unnecessary: short prefix MR witnesses often reject
before the inherited full-size Fermat exponent on repeated low-order lifts.
"""
from functools import cache
from math import gcd,prod


def primes(limit):
    s=bytearray(b'\1')*(limit+1);s[0]=s[1]=0
    for p in range(2,limit+1):
        if s[p]:
            yield p
            if p*p<=limit:s[p*p:limit+1:p]=b'\0'*((limit-p*p)//p+1)


P=tuple(primes(20000))
W=prod(P)


@cache
def accepts(n):
    if n<=20000:return n in P
    if gcd(n,W)>1:return False
    d=n-1;s=(d&-d).bit_length()-1;d>>=s
    x=pow(2,d,n)
    if x in (1,n-1):return True
    for _ in range(s-1):
        x=x*x%n
        if x==n-1:return True
        if x==1:return False
    return False
