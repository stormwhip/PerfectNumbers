"""Exact no-three T/19/5 rebate census; at most one base per CRT period."""
from functools import cache
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroMarket import P, Q, T, max_power, roots19
from H1ZeroMarketPositive import crt


@cache
def census(cap,J,H,C,work=300000):
    assert __debug__ and 0<=J<=17 and 0<=H<=29 and C>=0 and 1<=work<=300000
    hmax=max_power(cap,3)
    assert hmax+1<T and all(P.O.owner_registry()(q) for q in (T,Q,5))
    poss=[d for d in range(3,hmax+2,2) if (T-1)%d==0]
    cpows=[(0,1,1)]
    for c in range(1,C+1):
        k=5**c
        if k>hmax+1:break
        cpows.append((c,k,5))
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
    done=0; out=set()
    for j in range(J+1):
        m=T**j
        if j:
            rows=[]
            for d in poss:
                r=P.roots(d,j)
                if min(r)**(d-1)<=cap:rows.append((d,r))
            poss=[d for d,_ in rows]
        else:rows=[(1,(0,))]
        for (d,xs),b,(c,l,five) in product(rows,range(H+1),cpows):
            if j==b==c==0:continue
            bound=min(cap*cap,(m*Q**b*l)**4-1)
            for k,n,ys,s in qp[b]:
                h=lcm(d,k,l)-1
                if h<2 or h>hmax:continue
                # h>=2 all row types; for c>0, h>=5^c-1>=2c.
                assert h*s>=2*b and h>=2*c
                for x in xs:
                    if x and (x.bit_length()-1)*2*h>=bound.bit_length():continue
                    for y in ys:
                        done+=1
                        if done>work:return None,done
                        p=crt(x,m,y,n)
                        if c:p=crt(p,m*n,1,5)
                        assert 0<=p<m*n*five
                        if p in out or not P.possible(p,()):continue
                        if (p.bit_length()-1)*2*h>=bound.bit_length():continue
                        if p**(2*h)<=bound and pow(2,p-1,p)==1:out.add(p)
    return frozenset(out),done
