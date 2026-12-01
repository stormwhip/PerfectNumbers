"""Independent exact q^10 joint domain and true raw/direct/base set partition."""
from FrozenCore import *
from math import prod,gcd
from collections import Counter
from itertools import count

A=4098026841288271

def rho(z,e):return (z**(e+1)-1)//(z-1)

def state(rows):
    X=prod(z**f for z,f in rows);S=prod(rho(z,f) for z,f in rows)
    D=S//gcd(S,X)
    if gcd(X,D)!=1:return 'inner',0
    if X*D>B:return 'size',X*D
    if S>2*X:return 'ratio',X*D
    return 'live',X*D

def dom(rows,prime):
    X=prod(t**f for t,f in rows);S=prod(rho(t,f) for t,f in rows);D=S//gcd(S,X)
    h=C.valuation(D,prime);assert h>0
    M=X*(D//prime**h);assert prime%4==3
    L=[]
    for e in count(h):
        if M*prime**e>B:return L,e
        if e%2==0 and state(rows+[(prime,e)])[0]=='live':L.append(e)

def full10():
    rows=[(19,46),(O.q,10)];assert C.sigma(19,46)==O.q and pc.prime64(A) and pc.prime64(23)
    assert C.sigma(O.q,10)%(23*A)==0
    al,at=dom(rows,A);hl,ht=dom(rows,23)
    frozen=load(R/'DualKeyBreakthrough2400/F/Value10Direct.json')
    assert al==frozen['A10_domain_raw'] and at==frozen['A10_overflow'] and hl==frozen['p23_domain'] and ht==frozen['p23_overflow']
    cells={};counts=Counter()
    for a in al:
        for h in hl:
            r=rows+[(A,a),(23,h)];actual,u=state(r);expected=frozen['cells'][f'{a},{h}'];counts[expected,actual]+=1
            assert expected==actual or expected=='live' and actual=='ratio'
            if a<=20 and expected=='live':cells[f'{a}_{h}']=(r,actual)
    assert len(cells)==1534 and len(al)*len(hl)==3834
    return cells,counts

if __name__=='__main__':
    b,c=full10();print(c,'ratio',sum(x=='ratio' for _,x in b.values()))
