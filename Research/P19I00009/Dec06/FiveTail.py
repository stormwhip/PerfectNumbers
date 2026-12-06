"""Exact input-only return prices for the long fixed-Euler ordinary v5 axes."""
import argparse
from functools import cache
from fractions import Fraction
import json
from math import prod,isqrt
from pathlib import Path
import sys

H = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(H / 'Continuation' / 'Lead'),str(H)]
from H1F18 import F, run as _parent
from H1Ordinary5 import run as axis

parent = cache(_parent)

B = 10**2400


def sigma(p,e):
    return (p**(e+1)-1)//(p-1)


def val(n,p):
    k=0
    while n%p==0:
        n//=p
        k+=1
    return k


@cache
def primes(limit):
    z=bytearray(b'\x01')*limit
    z[:2]=b'\x00'*2
    for a in range(2,isqrt(limit-1)+1):
        if z[a]:
            z[a*a:limit:a]=b'\x00'*((limit-1-a*a)//a+1)
    return [p for p in range(2,limit) if z[p]]


def price(h,L):
    assert __debug__ and h in (6,12,16) and 3**5031>B
    assert L>=5
    par=parent()
    fixed=F | {3:h}
    assert par['scope']==[18,1] and h in par['v3_open']
    assert [(p,e) for p,e in fixed.items() if e%2]==[(42409,1)]
    banned=set(par['conditional_bans'])
    need_offset=sum(val(sigma(p,e),5) for p,e in fixed.items())
    fixed_core=prod(p**e for p,e in fixed.items())
    receivers=set(fixed)|{5}
    rebate=Fraction(1)
    exceptions=[]
    # For ordinary p, LTE and the even height force p≡1 mod 5 and h≥5^k−1.
    # For a fixed k use 5^k−1 even if that exact exponent is not compatible;
    # if every multiple of the index forces a banned prime the row is absent.
    for p in primes(L):
        if p%5 != 1 or p in banned or p in receivers:
            continue
        best=Fraction(1)
        k=1
        while 5**k<=5031:
            e=5**k-1
            if fixed_core*p**e>B:
                break
            z=sigma(p,e)
            if all(z%b for b in banned):
                best=min(best,Fraction(p**e,L**(4*k)))
            k+=1
        if best<1:
            exceptions.append(p)
            rebate*=best
    e=2
    while fixed_core*5**e*L**(4*max(e-need_offset,0))*rebate<=B:
        e+=2
    data,=axis([h])
    assert data['scope']==[18,1,h] and data['owner']==5
    return dict(scope=[18,1,3,h], cutoff=L, max_length=5031, paid_five=need_offset,
                exception_count=len(exceptions), first_strict_even=e,
                exclude=[v for v in data['open'] if v>=e], source_axis=data['open'], bare_tail=data['tail'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('h',type=int,nargs='+')
    p.add_argument('--cutoffs',type=int,nargs='+',default=[101,251,503,1009,2003,4001])
    a=p.parse_args()
    print(json.dumps([price(h,L) for h in a.h for L in a.cutoffs],sort_keys=True),flush=True)
