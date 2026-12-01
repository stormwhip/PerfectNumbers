"""Strictly bounded faster variant of the historical 39/20 ordinary price."""
from functools import cache
from fractions import Fraction
from math import prod
from VerifyOrigin61 import P,S,B,forbidden_lengths,value


@cache
def net(r,minimum=2):
    orders=[];offsets=[];maximum=[]
    assert r>=3 and r%2 and 3**5099>B
    for p,factors in ((P,(2,3,5)),(S,(2,3,269))):
        o=p-1
        for d in factors:
            while o%d==0 and pow(r,o//d,p)==1:o//=d
        if o==1:offset=0
        else:
            assert pow(r,o,p)==1
            offset=1;mod=p
            while pow(r,o,mod*p)==1:
                mod*=p;offset+=1
        orders.append(o);offsets.append(offset)
        k=0;s=p
        while s<=5099:k+=1;s*=p
        maximum.append(p**(offset+k) if o%2 else 1)
    maximum=prod(maximum)**39;bad=forbidden_lengths(r)
    b=None;k=None
    for h in range(2,5099,2):
        w=r**h
        if w>B:break
        if h<minimum or any((h+1)%o==0 for o in bad):continue
        z=w**20
        if b is not None and z>=maximum*b:break
        m=prod(p**(u+value(h+1,p)) for p,o,u in zip((P,S),orders,offsets) if (h+1)%o==0)
        if m==1 and b is not None and z>=b:continue
        v=Fraction(z,m**39)
        if b is None or v<b:b,k=v,h
    assert b is not None and b>=1
    return b,k
