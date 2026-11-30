"""Fractional column refund of q AND the linear emitter when its order exceeds three.
Exact per-depth domains, any relative location in root output. stdlib only.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Color import *
E=906;X=7**E;A=(7*X-1)//6
@cache
def constants(k,w):return positive_loss(E,k,w)*loss(E)**(2*(k+w))

def stages(k=8,w=7):
    a=k-w;c=2*k+w;D=constants(k,w); P=7**(k*E)*D.denominator;lim=B**k*D.numerator
    rec={}
    for s in range(241,680):
        Q=2*7**s-1;cut=P*Q**k*7**(c*(E-s));left=[]
        # Zero supply: emission of q excludes q from ALL selected cubic outputs.
        for tag,b in [('neg0',k),('pos0',a)]:
            if cut*2**b*Q**b<=lim*3**b:left.append(tag)
        # Positive order-one supply. Remove the source's tariff; its input h
        # must simultaneously exceed 2q*7^j/3, and h>=7^j-1. Both colours allowed.
        for tag,b,low in [('neg1',k,29),('pos1',a,43)]:
            for j in range(1,min(4,E-s)+1):
                if cut*max((2*Q*7**j)**b,(3*low**(7**j-1))**b)<=3**b*lim*7**(c*j):left.append(tag);break
        # Positive cubic emitting row, q does NOT divide Phi3(r): length >= 9
        # (otherwise h+1=3). For basic depth t the loss table ensures r>=7^t/R.
        # Reinsert this row at actual r^h and its own retained Phi3(r)/7^t.
        # Canceling only its 2k+2w baseline shares of r paid using R leaves
        # the genuine surplus r^{k(h-2)}, minus the shift 7^{c d}.
        # Stronger: gcd(q,Phi3)=1 and Phi3|sigma(r^h). Thus q divides the quotient
        # 1+r^3+...+r^(h-2) < (125/124) r^(h-2). If there is any length shift d,
        # charge 7^{c*d} to the rest of this *same* surplus (separate check below).
        # In fact 7^d and q both divide the quotient. This also refunds k*d shares.
        if cut*(124*Q)**k>lim*125**k*7**(4*(c-k)):
            rec[s]=left;continue
        R=loss(E); surviving=[]
        for j in range(1,E-s+1):
            for d in range(5):
                t=j-d
                if t<1:continue
                h=max(8,3*7**d-1); minr=max(5,(7**t*R.denominator+R.numerator-1)//R.numerator)
                # r^h>2Q*7^j/3 and r>=minr; h>=8. Thus r^(h-2)>=(2Q7^j/3)^(3/4).
                if cut**4*max((3**3*minr**(4*(h-2)))**k,(2*Q*7**j)**(3*k))<=3**(3*k)*(lim*7**(c*d))**4:
                    surviving.append((j,d));break
        if surviving:left.append(('cubic-not3',surviving[0][0],surviving[-1][0]))
        rec[s]=left
    for tag in ('neg0','pos0','neg1','pos1','cubic-not3'):
        ss=[s for s,r in rec.items() if not any((i==tag if isinstance(i,str) else i[0]==tag) for i in r)];print(tag,min(ss,default=None),max(ss,default=None),len(ss),flush=True)
    return rec
if __name__=='__main__':assert __debug__;stages()
