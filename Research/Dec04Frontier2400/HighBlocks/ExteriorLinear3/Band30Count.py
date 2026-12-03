"""Exact multiplicity-aware cofactor classification at the 3e25 endpoint."""
from math import gcd
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Band40Count import geometry,acceptable
from Cofactor import BAN,caps
from PureTail import W,phi,prime64,mr_witness
from Tail import iroot

L=3*10**25
U=4*10**25


def allowed(m,ell):
    if gcd(m,BAN)>1:return False
    if m%ell==0:
        m//=ell
        if m%ell==0:return False # LTE at the ramified factor
    for p in range(2,m+1):
        if not prime64(p) or p%(2*ell)!=1:continue
        while m%p==0:m//=p # no squarefree assumption
    return m==1


def cofactor_caps():
    composite,_,_=caps()
    assert L>=10**24>max(z for _,_,z in composite)
    evidence=[]
    for h in range(4,40,2):
        ell=h+1
        if not prime64(ell):continue
        r=min(10**8,iroot(W//L,h))
        m=phi(ell,r)//L
        modes=[i for i in range(2,m+1) if allowed(i,ell)]
        evidence.append([h,r,m,modes])
    assert max(m for _,_,m,_ in evidence)==13
    assert [(h,m) for h,_,_,modes in evidence for m in modes]==[(4,5),(12,13)]
    return evidence


def band_rows(lower,upper):
    assert (lower,upper)==(L,U)
    cofactor_caps()
    for c in (1,5,13):
        for r,h,q,v in geometry(lower,upper,c):
            if acceptable(r,h,q,v):yield c,r,h,q


def main():
    assert __debug__
    counts=[]
    for c in (1,5,13):
        raw=scoped=passed=0
        for r,h,q,v in geometry(L,U,c):
            raw+=1
            if not acceptable(r,h,q,v):continue
            scoped+=1
            if not any(mr_witness(q,z) for z in range(2,38)):passed+=1
        counts.append([c,raw,scoped,passed])
    assert counts==[[1,87699,5604,474],[5,26097,1549,169],[13,0,0,0]]
    print(json.dumps(dict(cofactor_caps=cofactor_caps(),counts=counts),sort_keys=True),flush=True)

if __name__=='__main__':main()
