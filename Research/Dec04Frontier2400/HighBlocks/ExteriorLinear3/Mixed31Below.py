"""Exact no-join arithmetic for the next emitter-return-31 cofactor shell."""
import json,sys
from math import isqrt
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Mixed31 import F,H,P,iroot,phi,prime64


def main():
    assert __debug__ and P==31
    w=iroot(H*31**78//F,40)
    q0=isqrt(w//62)+1
    q1=isqrt(3*w//930)+1
    assert q1==181184933103145455009059960
    assert 930*(q1-1)**2<=3*w<930*q1*q1 and q1<q0
    # c is an odd multiple of 31, c<465, and banned factors cannot occur.
    cs=[c for c in range(31,465,62) if all(c%p for p in (7,11,19))]
    assert cs==[31,93,155,279,403] and all(c%961 for c in cs)
    assert 1+3**3+3**6>max(cs)
    assert q1>max(phi(3,10**8),31*phi(9,5)) and q1*31**30>w
    assert phi(5,11)>155 and phi(13,3)>403
    # Phi_3(r)|c implies r^2<c, so the tiny search is exhaustive.
    rows={c:[r for r in range(3,isqrt(c)+1,2)
             if prime64(r) and r not in (7,11,19,31,3229) and c%phi(3,r)==0]
          for c in (93,279,403)}
    assert rows=={93:[5],279:[5],403:[3,5]}
    assert 5%3!=1
    assert pow(3,15,31)==30 and pow(5,2,13)==12
    # prime-length support for 31, 3, 5, and 13; absence of smaller odd orders
    assert [d for d in range(3,31,2) if prime64(d) and 30%d==0]==[3,5]
    assert [d for d in range(3,13,2) if prime64(d) and 12%d==0]==[3]
    assert all(sum(a**j for j in range(5))%4==1 for a in (1,3)) and 155%4==3
    print(json.dumps(dict(q_strict_upper=str(q1),cofactors=cs,tiny_phi3_rows=rows),sort_keys=True))

if __name__=='__main__':main()
