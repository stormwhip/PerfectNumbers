"""Exact third-axis domain in difficult t=18, f=2, U=e scopes."""
from functools import cache
from math import gcd,prod
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Replay import B,Q,S,sigma
U=40214467387
PIVOT={4:1832464176502791674251,
       6:sigma(U,6)//127,
       10:51439174589476501840605356435308843349950051160755251115094720885610831801505168661249,
       16:18757699,18:270047128733131222861031533,24:1832464176502791674251,
       28:3739,36:3739,40:3739}

@cache
def domain(e):
    p=PIVOT[e]
    A=sigma(Q,18)
    rows=[(19,18),(Q,18),(S,2),(U,e)]
    X=prod(z**k for z,k in rows)
    odd=Q*A*sigma(S,2)*sigma(U,e)
    d=odd//gcd(odd,X)
    assert d%p==0
    pp=p
    h=1
    term=d
    while term%p==0:term//=p
    allowed=[]
    while X*term*pp<=B:
        if (h%2==0 or h%4==p%4==1):
            sec=[*rows,(p,h)]
            x=X*pp
            S2=odd*sigma(p,h)
            o=S2//(1+h%2)
            if all(o%z**(k+1) for z,k in sec) and S2<=2*x and x*(o//gcd(x,o))<=B:
                allowed.append(h)
        pp*=p
        h+=1
    return p,allowed,h

if __name__=='__main__':
    for e in map(int,sys.argv[1:]):
        p,allowed,tail=domain(e)
        print(e,p,tail,*allowed)
