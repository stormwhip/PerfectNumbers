"""Integral r^c || Z, r^h || N; no squarefree assumption."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Emitter import *
from math import gcd
from functools import cache
@cache
def rr(n,k):return root(n,k)
def rows():
    out=[]
    # q>max(A,C) and q>h+1; ordinary emitter inside Z ; other Euler indices also work
    for Z in [A,C]:
        for c in range(1,1+Z.bit_length()):
            if R**c>Z//R:break
            rmax=rr(Z//R,c)
            for h in range(c+(c%2),1000,2):
                if X*R**h>B:break
                assert h+1<R and (R+1)**(h+1)<2*R**(h+1)
                # Euler and distinct ordinary opposite nonsquare-completion factor (>=R).
                # q <= 2 r^d; improve 2 to (1+1/(R-1))^number of cyclotomic terms <=1.00001
                d=sum(gcd(t,h+1)==1 for t in range(1,h+2));g=h-c
                assert h+1<=1000 and (R**1000)*10000 < ((R-1)**1000)*10001
                # q ≤ min(10001/10000 rmax^d, ( (10001/10000)^g (B/L/R)^d )^(1/(d+g)) ).
                # B/(LR) < 10^884; avoids powering a 2400-digit B by d.
                assert B < L*R*10**56*10**825
                if 10001*rmax**d<=10000*10**575 or 825*d+1<=575*(d+g):continue
                a=10**600;b=10**646
                # Need only the integer ceil decimal logarithm here (not a lattice witness).
                lo=575;hi=647
                while hi>lo+1:
                    k=(hi+lo)//2
                    if 10001*rmax**d<=10000*10**k or 825*d+1<=k*(d+g):hi=k
                    else:lo=k
                top=10**hi
                if top>10**600:out.append((top,c,h,d,269 if Z==A else 103))
    return sorted(out,reverse=True)
if __name__=='__main__':
    assert __debug__;verify_blocks();out=rows();top=max(out)[0];print('worst cases',[(len(str(q))-1,c,h,d,z) for q,c,h,d,z in out[:15]],flush=True)
    cut={(i,j) for i in range(1,269) for j in range(1,102) if 2*p**i*s**j-1>top};print('exact powers cutoff',len(cut),'threshold',top)
