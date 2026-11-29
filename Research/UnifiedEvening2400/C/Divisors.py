"""Exact divisor-class enumeration with dyadic windows and Euclidean linear forms."""
from math import gcd,isqrt

def divisors(n,s,r,stats=None,fast=False,limit=None):
    assert n>0 and s>=2 and 0<r<s and gcd(n*r,s)==1
    t=n*pow(r,-1,s)%s
    out=set()
    def put(d):
        if d>0 and d%s==r and n%d==0: out.add(d)
    put(r)
    if n%t==0: put(n//t)
    # x,y>=1 only; y+a*x == c (mod s).
    a=t*pow(r,-1,s)%s; c=((n-r*t)//s)*pow(r,-1,s)%s
    # A==a*B (mod s); include both coordinate axes.
    forms=[(s,0),(a,1)]
    while forms[-1][0]:
        A,B=forms[-2]; U,V=forms[-1]; q=A//U
        forms.append((A-q*U,B-q*V))
    idx=0
    X=1; xmax=(n//(s+t)-r)//s; k=0; widths=0
    if limit is not None: xmax=min(xmax,(limit-r)//s)
    while X<=xmax:
        H=min(xmax,2*X-1); Y=(n//(s*X+r)-t)//s
        # Minimize the number of congruence classes to scan in this box.
        if fast:
            while idx+1<len(forms) and forms[idx][0]*X>abs(forms[idx][1])*Y:idx+=1
            A,B=min(forms[max(0,idx-1):idx+1],key=lambda v:v[0]*(H-X)+abs(v[1])*(Y-1)) # Any form is correct.
        else:
            A,B=min(forms,key=lambda v:v[0]*(H-X)+abs(v[1])*(Y-1))
        lo=A*X+min(B,B*Y); hi=A*H+max(B,B*Y)
        first=lo+(B*c-lo)%s
        for w in range(first,hi+1,s):
            k+=1
            if not B:
                assert A==s
                put(s*(w//A)+r); continue
            if not A:
                assert abs(B)==s
                e=s*(w//B)+t
                if e>0 and n%e==0: put(n//e)
                continue
            # d=s*x+r, e=s*y+t, A*d+B*e=sw+Ar+Bt.
            v=s*w+A*r+B*t; delta=v*v-4*A*B*n
            if delta<0: continue
            u=isqrt(delta)
            if u*u!=delta: continue
            for h in (v+u,v-u):
                if h%(2*A)==0: put(h//(2*A))
        widths+=1; X*=2
    if stats is not None: stats.append((widths,k))
    return sorted(out)
