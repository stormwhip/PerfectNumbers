"""Scaled 5-return CRT census for the no-three proof, bounded affine offsets."""
from functools import cache
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroMarket import P, Q, T, max_power, roots19
from H1ZeroMarketPositive import crt, floor_root, sieve_window, sieve_primes


@cache
def census(cap,J,H,C,L,terms=300000):
    assert __debug__ and 5<=L<=1_048_576 and 0<terms<=300000
    assert 0<=J<=17 and 0<=H<=29 and C>=0 and all(P.O.owner_registry()(q) for q in (T,Q,5))
    hmax=max_power(cap,3); assert hmax+1<T
    orders=[d for d in range(3,hmax+2,2) if (T-1)%d==0]
    cp=[(c,5**c) for c in range(C+1) if 5**c<=hmax+1]
    qp={0:[(1,1,(0,),0)]}
    for b in range(1,H+1):
        z=[]
        if Q**b<=hmax+1:z.append((Q**b,Q,(1,),1))
        for d in (3,9):
            k=d
            for r in range(b):
                if k>hmax+1:break
                z.append((k,Q**(b-r),roots19(d,b-r),b-r));k*=Q
        qp[b]=z
    ntested=0; count_windows=0; bases=set()
    for j in range(J+1):
        m=T**j
        if j:
            rows=[]
            for d in orders:
                r=P.roots(d,j)
                if min(r)**(d-1)<=cap:rows.append((d,r))
            orders=[d for d,_ in rows]
        else:rows=[(1,(0,))]
        for (d,xs),b,(c,five) in product(rows,range(H+1),cp):
            if j==b==c==0:continue
            bound=min(cap*cap,(m*Q**b*L**c)**4-1)
            for k,n,ys,s in qp[b]:
                h=lcm(d,k,five)-1
                if h<2 or h>hmax:continue
                assert h*s>=2*b and h>=4*c
                step=m*n*(5 if c else 1)
                for x,y in product(xs,ys):
                    if x and (x.bit_length()-1)*2*h>=bound.bit_length():continue
                    p=crt(x,m,y,n)
                    if c:p=crt(p,m*n,1,5)
                    assert 0<=p<step
                    start=p+max(0,(3-p+step-1)//step)*step
                    if (start.bit_length()-1)*2*h>=bound.bit_length() or start**(2*h)>bound:continue
                    top=floor_root(bound,2*h)
                    assert top<step if not c else (5*top)**2<=L*step*step
                    count=max(0,1+(top-start)//step)
                    ntested+=count; count_windows+=1
                    if ntested>terms:return None,dict(terms=ntested,windows=count_windows,complete=False)
                    scan=range(start,top+1,step) if count<12 else sieve_window(start,step,count,sieve_primes())
                    for p in scan:
                        if p in bases or not P.possible(p,()):continue
                        if pow(2,p-1,p)==1:bases.add(p)
    return frozenset(bases),dict(terms=ntested,windows=count_windows,complete=True)
