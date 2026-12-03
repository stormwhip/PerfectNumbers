"""Short-polynomial certificate for (s*x+r)^e | N. The old verifier is e=1.
A triangular row N^max(0,ceil((u-j)/e))*(x+c)^min(j,u)*x^max(0,j-u)
is divisible by the u-th power of the actual divisor base at its root.
"""
from pathlib import Path
from functools import reduce
from math import gcd,comb
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[1]/'CHGN2400'));from Verify import window_parameters,in_lattice,primitive,polyval,polygcd,integer_roots

def rows(n,c,h,u,e):
    assert 1<=e<=2 and 1<=u<h<=64
    return [[n**((u-j+e-1)//e)*comb(j,k)*c**(j-k) for k in range(j+1)] if j<=u else [0]*(j-u)+[comb(u,k)*c**(u-k) for k in range(u+1)] for j in range(h)]

def verify(n,s,r,l,t,e,proof):
    assert __debug__ and gcd(n,s)==gcd(r,s)==1 and 0<=l<=t and 0<r<s
    if proof=='direct':
        assert t-l<32;return [s*x+r for x in range(l,t+1) if n%(s*x+r)**e==0]
    h,u,cc=proof;assert cc and len(cc)<=h;mid,X,D,c=window_parameters(n,s,r,l,t);rs=rows(n,c,h,u,e);polys=[]
    for v in cc:
        assert in_lattice(rs,v) and 0<sum(abs(a)*X**j for j,a in enumerate(v))<D**u;polys.append(primitive(v))
    for p in (2,3,5,7,11,13,17,19):
        if not any(all(polyval(v,x,p)==0 for v in polys) for x in range(p)):return []
    g=reduce(polygcd,polys,[]);return [s*(mid+x)+r for x in integer_roots(g,l-mid,t-mid) if n%(s*(mid+x)+r)**e==0]

def controls():
    # 35 is a divisor but its square is not; 7^2 is a divisor. The parity of the power qualifier matters.
    n=7**2*5*11;s=4;r=3;assert 35 in verify(n,s,r,0,10,1,'direct') and 35 not in verify(n,s,r,0,10,2,'direct') and 7 in verify(n,s,r,0,10,2,'direct')
    for e in (1,2):
        for h in range(3,8):
            for u in range(1,h):
                for v in rows(n,13,h,u,e):
                    for d in (7,):assert sum(a*(-13+d)**j for j,a in enumerate(v))%d**u==0
if __name__=='__main__':controls();print('PASS power-divisor controls')
