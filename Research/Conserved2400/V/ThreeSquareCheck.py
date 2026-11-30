"""Full 7:906, 3 present, remaining quadratic emitter. Distinct min-residue arithmetic;
conditional on independently accepted 220-digit 3-tree, j>=130 and three-factor lemma.
Test any s=116..679 (no 512 upper cap assumed). No root shape or m assumed prime.
"""
from SlitCheck import X,A,B,C,minres
from math import isqrt
from functools import cache
import sys
@cache
def cube(j):
    m=7**j;# derivative Hensel recursion for both primitive classes
    if j==1:return [2,4]
    n=m//7;return [p+n*(-((p*p+p+1)//n)*pow(2*p+1,-1,7)%7) for p in cube(j-1)]

def first(lo,r,m):return lo+(r-lo)%m

def check(c,loS=116,hiS=679):
    assert c in [0,1,2];counts=[0,0];L=10**220
    for s in range(loS,hiS+1):
        Y=7**s;Q=2*Y-1
        for j in range(130,min(906-s,254 if c==1 else 139 if c==2 else 906)+1):
            z=7**j;P=min(Y,z);K=10**111*Y**2;Xroom=B//(X*A*L*Q);tax=C**(6 if c==0 else 4)
            hi=isqrt(B//(X*L*Q));hi=min(hi,isqrt(Xroom//C)) if not c else min(hi,Xroom,A//C**2) if c==1 else min(hi,isqrt(A//C**2))
            if c==2 and (18*A)**2+9*A*Q<Y*z*Q**2:continue
            if hi<1:continue
            for _ in range(5):
                hi=min(hi,isqrt(K*z*z//(L*Q*tax)))
                if not hi:break
                tax=max(tax,(A//hi**c)//(49**(906-s-j)))
            if hi<1:continue
            wmax=3*K*z//(2*Q*Q*L*tax);step=3628 if c else 2;mod=step*z
            if not wmax:continue
            low=max(C*z+1 if c else max(1,z//762),isqrt((2*Q*z-1)//3)+1)
            for x in cube(j):
                r=x+z*((1-x)*pow(z,-1,step)%step);blow=max(low,r)
                if blow>hi:continue
                st=first(blow,r,mod);length=1+(hi-st)//mod
                if length<=0 or minres(length,P,-step*(2*st+1),-((st**2+st+1)//z))>wmax:continue
                while blow<=hi:
                    upper=min(hi,2*blow-1);lowb=blow;blow=upper+1;start=first(lowb,r,mod);n=1+(upper-start)//mod
                    if n<=0:continue
                    W=min(wmax,(upper*upper+upper+1)//(Q*z));counts[0]+=1
                    if not W or minres(n,P,-step*(2*start+1),-((start**2+start+1)//z))>W:continue
                    assert c,('outside survives',s,j,lowb,upper,W)
                    # b=A/r^c. f=36b²−6b+1, f/z = g*(u mod P), u=Φ3(r)/z;
                    # r's exact root class gives b mod z, and r=1 mod3628 gives b=1 mod3628.
                    l2=(A+upper**c-1)//upper**c;h2=A//lowb**c;x2=A*pow(x,-c,z)%z;x2+=z*((1-x2)*pow(z,-1,step)%step);b=first(l2,x2,mod)
                    if b>h2:continue
                    counts[1]+=1;f=36*b*b-6*b+1;assert f%z==0;g=36*b*b if c==1 else 12*b*(6*b-1)
                    inv=pow(g,-1,P);assert minres(1+(h2-b)//mod,P,-step*(72*b-6)*inv,-f//z*inv)>W,('inside survives',c,s,j,lowb,upper,W)
    print('3-present, c,depth range,primal/complement tested',c,loS,hiS,counts,flush=True)
if __name__=='__main__':
    assert __debug__;sys.setrecursionlimit(2000);check(*map(int,sys.argv[1:]))
