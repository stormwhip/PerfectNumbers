"""No-3, internal r^2||N and r^2||A. Independent minimum-residue search on both actual factors.
Uses certified external ordinary 160+ size/240+ colour surplus, k=8,w=7. No imported F search.
"""
from SlitCheck import *

def first(low,r,m):return low+(r-low)%m

def main(c=2,credit=240,s0=241,s1=679):
    assert c in (1,2)
    d=losses([906])[906]**30*ordone(8,7);U=B**8*d.numerator;prev=(2,4);zr=7;roots={}
    for j in range(1,255):
        roots[j]=prev;prev=tuple(r+zr*(-((r*r+r+1)//zr)*pow(2*r+1,-1,7)%7) for r in prev);zr*=7
    assert A%10884==1
    wins=fl=0
    for s in range(s0,s1+1):
        Y=7**s;Q=2*Y-1;V=7**(8*906+23*(906-s))*d.denominator*10**credit
        # r is negative, r|A => (7/r)=1 by odd order907; (r/7)=1 by order3; QR gives r=1 mod4.
        for j in range(59,min(906-s,139 if c==2 else 254)+1):
            z=7**j;P=min(z,Y);assert z*P<=7**907 and s+j<=906 and (7**907)%(z*P)==0
            if c==2 and (18*A)**2+9*A*Q<Y*z*Q**2:continue
            if V*Q**16*2**8>U*3**8*z**15:continue
            hi=min(isqrt(A) if c==2 else B//(X*A*10**160*Q),isqrt(B//(X*10**160*Q)));lo=max(C*z+1,isqrt((2*Q*z-1)//3)+1)
            if lo>hi:continue
            for _ in range(4):
                rest=A//hi**c;tax=max(1,isqrt(rest),rest**8//7**(23*(906-s-j)));hi=min(hi,z*(1+iroot(U//(V*Q*tax),30))-1)
                if lo>hi:break
            if lo>hi:continue
            W=iroot(U*3**8*z**15//(V*Q**16*2**8*tax),15)
            for residue in roots[j]:
                # CRT: r=5 mod6 and r=1 mod3628. b=A/r²=1 mod 10884.
                m=10884*z;r0=residue+z*((1+3628*((2-1)%3)-residue)*pow(z,-1,10884)%10884)
                assert r0%6==5 and r0%3628==1
                a=lo
                start=first(lo,r0,m);length=(hi-start)//m+1
                if not W or length<=0 or minres(length,P,-10884*(2*start+1),-((start**2+start+1)//z))>W:continue
                while a<=hi:
                    b=min(2*a-1,hi);r=first(a,r0,m);a0=a;a=b+1
                    if r>b:continue
                    w=min(W,(b*b+b+1)//(z*Q));n=(b-r)//m+1;wins+=1
                    if minres(n,P,-10884*(2*r+1),-((r*r+r+1)//z))>w:continue
                    # u=Phi3(r)/z; w=-u mod P. b'² etc via (r²+1-zu)^2=r².
                    low=(A+b**c-1)//b**c;high=A//a0**c;bc=A*pow(residue,-c,z)%z
                    bres=1+3628*((2**c-1)%3);bc+=z*((bres-bc)*pow(z,-1,10884)%10884);bc=first(low,bc,m)
                    if bc>high:continue
                    f=36*bc*bc-6*bc+1;g=12*bc*(6*bc-1) if c==2 else 36*bc**2;assert f%z==0
                    off=-(f//z)*pow(g,-1,P);step=-10884*(72*bc-6)*pow(g,-1,P);fl+=1
                    assert minres((high-bc)//m+1,P,step,off)>w,(s,j,lo,hi,w)
    print('s',s0,s1,'internal square/multiplicity and credit',c,credit,'primal and dual band tests:',wins,fl,flush=True)
if __name__=='__main__':
    import sys
    assert __debug__;main(*map(int,sys.argv[1:]))
