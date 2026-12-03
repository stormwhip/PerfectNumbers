"""Exact arithmetic for the exterior linear M=1, K=31 tail."""
import json,sys
from math import isqrt
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from PureTail import F,H
from Tail import P,S,iroot,phi,prime64


def main():
    assert __debug__ and P==31 and S==3229 and prime64(P)
    W31=iroot(H*P**78//F,40)
    assert W31==10176673794913301053442132082844331243374117808113230231
    q0=isqrt(W31//(2*P))+1
    assert q0==405141826917385152628390728
    assert 2*P*(q0-1)**2<=W31<2*P*q0*q0
    # Product of two cyclotomic atoms: ell>=5 is already too large for 31.
    assert phi(5,3)>P
    assert [r for r in range(3,6,2) if phi(3,r)==P]==[5]
    assert phi(9,5)==15751<q0 and 31*15751<q0
    # Prime length: order divides 30 unless 31 is ramified.
    assert [p for p in range(3,31,2) if prime64(p) and 30%p==0]==[3,5]
    assert phi(3,10**8)<q0
    assert all(sum(r**j for j in range(5))%4==1 for r in (1,3)) and P%4==3
    assert q0*31**30>W31
    print(json.dumps(dict(M=1,K=31,W31=str(W31),q_strict_upper=str(q0)),sort_keys=True))

if __name__=='__main__':main()
