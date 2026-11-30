"""Zero-coordinates are not zero sigma inflow: CRT nontrivial roots of either quadratic when alpha=5."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Summary import *
A0=sys.path.copy();sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'JointFrontier2400'/'Agents'/'C'))
from Axis31 import lifted

def run(a=39,b=20,K=42):
    gs=banks(a,b);M=p**268*s**101;done=[];all9=[]
    for t,z,maxh,hist,cap in [(p,s,268,65,101),(s,p,101,30,268)]:
        row=[];nine=[];H=z*z # verified Nielsen 2015 Lemma 3.3, target not 7, q<T' = 10^1000 from X q^9<=B
        assert X*(10**1000)**9>B
        for h in range(1,hist):
            m=t**h;Q=2*m-1; mod=4*m
            k=getk(gs,268-int(t==p)*h,101-int(t==s)*h)
            U=1<<((k+15)//16);Kloc=10**K if Q>10**8 else 1
            # All alpha>=9: using entire other coordinate's capacity AND LTE portion of positive coordinate bounded by alpha+1.
            # q^(a/b scale) <= ; q^(alpha-9) absorbs (alpha+1)^a/b/10^a/b. Test alpha=9 with V<=10.
            base=B**b*U
            if ((X*Kloc*Q**9)**b*(M//(m*z**cap))**a>base*10**a or
                X*Kloc*Q**9>B or (L*Kloc*Q**9>B and ((t==p and h>=64) or (t==s and h>=30))) or
                L*Kloc*Q**9>B*max(A,C) or
                (X*Kloc)**b*Q**(9*b-a)*(M//m)**a>base*(10*H)**a):nine.append(h)
            else:continue
            def empty(res,per,m0):
                bound=root(base*m0**a//((X*Kloc)**b*M**a),5*b)
                if res+300*per<=bound:return False
                for q in range(res,bound+1,per):
                    if q<=1 or pow(2,q-1,q)==1:return False
                return True
            if not empty(Q,mod,m):continue
            if all(empty(Q+mod*((r-Q)*pow(mod,-1,zz)%zz),mod*zz,m*zz) for sg in (1,-1) for zz,rr in lifted(z,sg,cap) for r in rr):row.append(h)
        print('axis',t,'new >=5 vs previous tail',row,'>=9',nine,flush=True);done.append(row);all9.append(nine)
    return done,all9
if __name__=='__main__':assert __debug__;run()
