"""Single-axis extension with 1/20 ordinary internal collateral. No need to prove external Euler."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Summary import *
from Internal import rt
from Axes import lifted

def run():
 a,b=39,20;gs=banks(a,b);Y=p**268*s**101;out=[]
 for t,z,end,cap in [(p,s,28,101),(s,p,30,268)]:
    row=[];nines=[]
    for h in range(1,end):
        m=t**h;Q=2*m-1;mod=4*m;U=1<<((getk(gs,268-int(t==p)*h,101-int(t==s)*h)+15)//16);K=10**42 if Q>10**8 else 1
        # collateral D^(1/20)/q^(alpha/20); first reserve it without special q reciprocity assumption
        den=K*root(D,20)*root(Q,20)**15
        rat=F(B**b*U*m**a,(X*den)**b*Y**a);P=rat.numerator;d=rat.denominator
        # Use q^(9*19/20) >= q^7 * floor(Q^(1/20))^31; we already include ^15, further 16. General alpha>=9 absorbs length.
        if d*Q**(7*b-a)*root(Q,20)**(16*b)<=P*(10*z*z)**a:continue
        nines.append(h)
        def ok(q,period,Z):
            # q^4 floor(Q^(1/20))^15 lower-bounds q^(5*19/20); Z exact other axis
            scale=P*Z**a
            if (q.bit_length()-1)*4*b+d.bit_length()-1>=scale.bit_length():return True
            if q**(4*b)*d>scale:return True
            if (q+100*period)**(4*b)*d<=scale:return False
            while q**(4*b)*d<=scale:
                if pow(2,q-1,q)==1:return False
                q+=period
            return True
        if ok(Q,mod,1) and all(ok(Q+mod*((r-Q)*pow(mod,-1,zz)%zz),mod*zz,zz) for sg in (1,-1) for zz,rs in lifted(z,sg,cap) for r in rs):row.append(h)
    print('reserved axis',t,'all alpha>=5 closed',row,'alpha>=9 rough',nines,flush=True);out.append(row)
 return out
if __name__=='__main__':assert __debug__;run()
