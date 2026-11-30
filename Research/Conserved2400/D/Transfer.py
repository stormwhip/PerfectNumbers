"""Certificate of small tax absorption by selected outputs and one true emitter."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Emitter import *
from math import prod
K=10**56
# For external Euler q>T, j,i arbitrary, q^alpha odd sigma(q^alpha)/P has denominator 2.
# To multiply the small tax one has to refund its share of sigma(q^alpha). We deliberately
# do NOT multiply K into that output. However on the *input* bound L q^alpha K is valid.
# In the one-time emitter bound, an internal emitter cannot overlap the small fee.
def outside_one(q):
    # For external emitter no K. For internal Z use the other odd-support prime >=R,
    # plus r^c<=max(A,C)/R, all distinct from the small and Euler inputs.
    return q>max(A,C) and 2*L*q*q>3*B and 2*L*R**2*K*q*q>3*B*max(A,C)

def row0(i,j):return 31**i*3229**j

def baseline(i,j):return row0(i,j)>=10**645

def final():
    # Upper on q via integer division; min case exterior vs interior; any alpha.
    Q=max(max(A,C),isqrt(3*B//(2*L)),isqrt(3*B*max(A,C)//(2*L*R**2*K)))
    assert outside_one(Q+1);cells=[];fer=[];missing=[]
    mcap=4001
    for i in range(1,269):
        for j in range(1,102):
            m=row0(i,j)
            if 2*m-1>Q:cells.append((i,j));continue
            if (4*mcap+2)*m-1<=Q:continue # do not truncate a class
            for q in range(2*m-1,Q+1,4*m):
                if q%31==0 or q%3229==0 or gcd((q+1)//(2*m),31*3229*7*11*19)>1:continue
                if any(q%k==0 for k in SMALL):continue
                if pow(2,q-1,q)!=1:continue
                missing.append((i,j));break
            else:fer.append((i,j))
    print('q upper floor',len(str(Q))-1,'Q=',Q,'mass,CRT,baseline',len(cells),len(fer),sum(baseline(i,j) for i in range(1,269) for j in range(1,102)),flush=True)
    return Q,cells,fer
SMALL=[k for k in range(3,2000,2) if all(k%d for d in range(2,isqrt(k)+1))]
if __name__=='__main__':assert __debug__;final()
