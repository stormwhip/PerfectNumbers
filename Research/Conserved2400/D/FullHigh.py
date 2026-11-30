"""For each positive pair, solve all alpha>=9 and alpha=5 separately; do not call each pair a key."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from InteriorPrice import *

def run():
    obj=json.loads((Path(__file__).resolve().parent/'Reserved.json').read_bytes());dom=set(map(tuple,obj['remain']));gs=banks(39,20);a,b=39,20;Y=p**268*s**101
    counts={}
    for alpha in (9,13,17,21,25,29,33):
        left=[];fd=20
        for i,j in dom:
            m=p**i*s**j;Q=2*m-1;mod=4*m;U=1<<((getk(gs,268-i,101-j)+15)//16)
            u0=(Y//m)**a*X**b;fixed=B**b*U*(alpha+1)**a
            for k in range(2,403,4):
                q=k*m-1;u=u0*(10**(42*b) if q>10**8 else 1)
                # assume all alpha >= given alpha, q^(alpha-alpha0) absorbs (alpha+1)/(alpha0+1).
                if u*(root(A,fd)*q**alpha)**b>fixed or u*(root(D,fd)*q**(alpha*19//20)*root(q,20)**((alpha*19)%20))**b>fixed:break
                if gcd(k//2,7*11*19*p*s)>1 or any(q%d==0 for d in Transfer.SMALL):continue
                if pow(2,q-1,q)==1:left.append((i,j));break
            else:left.append((i,j))
        print('all >=',alpha,'rem',len(left),sorted(left),flush=True);counts[str(alpha)]=len(left)
    return counts
if __name__=='__main__':assert __debug__;run()
