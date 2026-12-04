"""A second modulus layer for the 22 exact Phi13 carrier windows."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child2 import authenticated_state
from H72V2Child2Phi13 import compute
from Domain import E,R
from Linear import part
from math import gcd,prod


def floor_sum(n,m,a,b):
    """Sum floor((a*i+b)/m) for 0<=i<n, also for negative a or b."""
    assert n>=0 and m>0
    total=0
    while True:
        q,a=divmod(a,m);total+=q*n*(n-1)//2
        q,b=divmod(b,m);total+=q*n
        top=a*n+b
        if top<m:return total
        n,b=divmod(top,m)
        a,m=m,a


def match_count(Z,l,u,c,d,m):
    assert 0<l<=u and 0<c<=d and (u-l)%m==(d-c)%m==0
    # Start at actual endpoints: (l+m*x)(c+m*y)=Z. Reduction modulo m²
    # leaves the exact necessary linear residue for the quotient index y.
    assert (Z-l*c)%m==0 and gcd(l,m)==1
    n=(u-l)//m+1;k=(d-c)//m+1
    if k>=m: return None
    inv=pow(l,-1,m)
    a=(-c*inv)%m;b=(((Z-l*c)//m)*inv)%m
    # The difference counts residues >= k. No enumeration of x or y.
    return n-(floor_sum(n,m,a,b+m-k)-floor_sum(n,m,a,b))


def run():
    assert __debug__
    rows,_,owners=authenticated_state();_,_,D=E.state(rows)
    unnamed=D//prod(p**R.C.valuation(D,p) for p in owners)
    Z=gcd(part(R.T,13),unnamed)
    w=compute();assert w['scope']==[72,2,2,13] and w['complete'] and len(w['remaining'])==22
    counts=[match_count(Z,l,u,c,d,m) for _,_,l,u,c,d,m in w['remaining']]
    return dict(scope=w['scope'],counts=counts,closed=all(x==0 for x in counts))

if __name__=='__main__':
    # Exhaustive small-domain check of signed floors and the residue identity.
    for m in range(1,12):
        for a in range(-m,m+1):
            for b in range(-m,m+1):
                for n in range(m+2):
                    assert floor_sum(n,m,a,b)==sum((a*i+b)//m for i in range(n))
    z=run();assert z['counts']==[0]*22 and z['closed']
    print(json.dumps(z),flush=True)
