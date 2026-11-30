"""Axis alpha=5 only needs the other target's CRT roots. Binary caps indexed by unknown depth (cache)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Summary import *
from Internal import rt
from Axes import lifted

def run():
 a,b=39,20;gs=banks(a,b);Y=p**268*s**101;out=[]
 for t,z,end,cap in [(p,s,65,101),(s,p,30,268)]:
    row=[];nines=[]
    for h in range(1,end):
        m=t**h;Q=2*m-1;mod=4*m;U=1<<((getk(gs,268-int(t==p)*h,101-int(t==s)*h)+15)//16);K=10**42 if Q>10**8 else 1
        rat=F(B**b*U*m**a,(X*K)**b*Y**a);P=rat.numerator;D=rat.denominator
        # For zero coord z assume q not fixing q+1. For high-alpha bound all possible orders via Nielsen.
        if D*Q**(9*b-a)<=P*(10*z*z)**a:continue
        nines.append(h)
        # Upper q from q^(5b)<=rat*z^(ka). Compute outward-rounded logarithm to base 2;
        # most windows with huge CRT representatives close immediately.
        def ok(q,period,Z):
            scale=P*Z**a
            if (q.bit_length()-1)*5*b+D.bit_length()-1>=scale.bit_length():return True
            if q**(5*b)*D>scale:return True
            if (q+100*period)**(5*b)*D<=scale:return False
            while q**(5*b)*D<=scale:
                if pow(2,q-1,q)==1:return False
                q+=period
            return True
        if ok(Q,mod,1) and all(ok(Q+mod*((r-Q)*pow(mod,-1,zz)%zz),mod*zz,zz) for sg in (1,-1) for zz,rs in lifted(z,sg,cap) for r in rs):row.append(h)
    print('axis',t,'all alpha>=5 newly excluded',row,'alpha>=9 rough screen',nines,flush=True);out.append(row)
 return out
if __name__=='__main__':assert __debug__;run()
