"""Exact CRT for the unfixed zero coordinate of a fifth-power Euler source."""
from math import gcd
from collections import Counter
B=10**2400; X=31**268*3229**102; A=(31**269-1)//30//3229; C=(3229**103-1)//3228; L=X*A*C

def lifted(p,sg,h):
    r=[x for x in range(1,p) if (x*x+sg*x+1)%p==0]; t=p
    for k in range(1,h+1):
        yield t,r
        r=[x+t*(-((x*x+sg*x+1)//t)*pow(2*x+sg,-1,p)%p) for x in r];t*=p

def axis(p,h,z,cap):
    m=p**h; mod=4*m; a=2*m-1 # Euler congruence and lower bound on positive axis
    # For alpha>=9, q^9 alone. For alpha=5 let v_z(output)=k<=cap.
    # Raise k=0 lower bound by eliminating cheap composite q's, also do this in each CRT class.
    if L*a**9<=B and L*a**18<=20*B*m*z**cap:return False
    def fail(Q,period,t):
        while L*Q**10<=2*B*m*t:
            if pow(2,Q-1,Q)==1:return False
            Q+=period
        return True
    if not fail(a,mod,1):return False
    for sg in (1,-1):
        for t,roots in lifted(z,sg,cap):
            for r in roots:
                Q=a+mod*((r-a)*pow(mod,-1,t)%t)
                if not fail(Q,mod*t,t):return False
    return True

if __name__=='__main__':
    for p,z,lo,hi,cap in [(31,3229,64,84,101),(3229,31,30,36,268)]:
        print(p,[h for h in range(lo,hi+1) if axis(p,h,z,cap)])
