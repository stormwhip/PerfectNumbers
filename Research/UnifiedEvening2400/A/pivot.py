"""Exact extension of the inherited five forests by a named divisor of D."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extra_forest import ck,transfer,packet
from verify import val

def trial(i,p):
    br=packet['branches'][i];P=[tuple(z) for z in br['prefix']];X,A,s,D=ck.state(P);c=val(D,p);assert c>0
    B=10**2400;els=not any(h%2 for q,h in P) and p%4==1
    rem=[];forest=[];direct=[];h=c
    while X*D*p**(h-c)<=B:
        if h%2==0 or (els and h%4==1):
            s1=ck.sig(p,h);X1=X*p**h
            S=s*(s1//(2 if h%2 else 1));D1=S//ck.gcd(X1,S)
            if A*s1>2*X1 or ck.gcd(D1,X1)!=1 or X1*D1>B:direct.append(h)
            else:
                b=transfer(br,[(p,h)]); (forest if b>B else rem).append([h,ck.floor10(b)])
        h+=1
    return dict(row=i+1,p=p,raw_tail=h,open=rem,forest_excluded=forest,direct_excluded=direct)
if __name__=='__main__':print(json.dumps(trial(int(sys.argv[1])-1,int(sys.argv[2])),indent=2))
