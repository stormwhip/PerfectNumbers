"""Small-base domain and exact far cuts; DFS budgets are separately verified premises."""
import sys
from pathlib import Path
from math import gcd,isqrt
sys.path.insert(0,str(Path(__file__).resolve().parent));from OriginAxis import X,Y,D,H,P,S

def run():
    K={(0,0):83,(0,1):89,(1,0):86,(1,1):92,(2,0):88,(3,0):91,(4,0):94};U=10**8;direct={};near=set();V=X**40*D**5*Y**78
    for i in range(269):
        m=P**i
        if 2*m>U+1:break
        for j in range(102):
            if 2*m>U+1:break
            ij=i,j;near.add(ij)
            if ij in K:assert V*10**(40*K[ij])>H*m**78
            else:
                proof=[]
                for k in range(1,(U+1)//(2*m)+1,2):
                    if gcd(k,7*11*19*31*3229)!=1:continue
                    q=2*m*k-1;div=next((d for d in range(2,isqrt(q)+1) if q%d==0),None);assert div is not None;proof.append((k,div))
                direct[ij]=proof
            m*=S
    assert set(direct)=={(0,2),(2,1),(5,0)} and len(near)==10
    # Directly check all near points (the scope containing all five proposed whole returns),
    # with the conservative assumption that every internal position could occur.
    whole=[]
    for i,j in sorted(near):
        m=P**i*S**j;left=V*10**(83*40);rhs=H*m**78
        if left*max(U+1,2*m-1)**40>rhs and left*max(10**11+1,2*m-1)**35>rhs:whole.append((i,j))
    assert whole==[(0,0),(0,1),(1,0),(2,0),(3,0)];print('PASS ten exact near cells; direct witnesses',direct,'; far full',whole)
if __name__=='__main__':run()
