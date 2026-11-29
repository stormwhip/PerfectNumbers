"""Collapse the single surviving Euler-29 exponent to one source exponent."""
from math import gcd,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Negative31 import A,C,X,B

def run():
    assert gcd(25*29,A*C*X)==1 and X*100001**1000>B; out=[]
    for g in range(4,1000,2):
        if X*25*29*100001**g>B:break
        n=g+1
        if n%5 or (n%7 and n%29):continue
        if n%25==0:continue # exact missing 5 valuation must be one
        # M=31,3229 part of sigma(r^g); order d>1 allows only Phi_d
        # plus v_p(n). Phi_d(r) <= (r+1)^phi(d), all roots of unit modulus.
        # Use deliberately loose (r+1)^phi <= (2r)^phi and n^2 for both LTE.
        loss=0
        for p in (31,3229):
            ds=[d for d in range(2,n+1) if (p-1)%d==0 and n%d==0]
            loss+=max([0]+[sum(gcd(j,d)==1 for j in range(1,d+1)) for d in ds])
        # W=odd output outside X is > r^(g-loss)/(2^loss n^2).
        # X D W and extra actual component r^g with max(A,C) overlap.
        # Add no size for 25,29 here because already in W sometimes.
        den=(2**loss)*n*n
        outside=X*A*C*100001**(2*g-loss)>B*den
        inside=X*A*C*100000001**(2*g-loss)>B*den*max(A,C)
        out.append(dict(g=g,loss_degree=loss,outside=outside,inside=inside))
    assert [row['g'] for row in out if not (row['outside'] and row['inside'])]==[34]
    row=out[0];loss=row['loss_degree'];n=35;den=2**loss*n*n
    # Bound the remaining r in the two locations.
    def root(a,d):
        lo,hi=0,1<<(a.bit_length()//d+1)
        while hi>lo+1:
            m=(hi+lo)//2
            if m**d<=a:lo=m
            else:hi=m
        return lo
    return dict(by_exponent=out,r_max_outside=root(B*den//(X*A*C),68-loss),r_max_inside=root(B*den*max(A,C)//(X*A*C),68-loss))
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
