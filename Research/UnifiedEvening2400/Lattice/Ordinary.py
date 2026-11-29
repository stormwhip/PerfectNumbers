"""(11,16), f=52, joint output of two forced ordinary rows plus Euler's inbound."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import gcd,lcm,isqrt,prod
B=10**2400;t=(11**17-1)//10;H=(t**53-1)//(t-1);X=11**16*t**52
p,s=38903,987391
assert __debug__ and all(all(x%d for d in range(2,isqrt(x)+1)) for x in (p,s))
assert H%p==H%s==0 and H%(p*p) and H%(s*s) and p%4==s%4==3
assert gcd(H,X)==1

def sig(z,k):return (z**(k+1)-1)//(z-1)
def strip(v,z):
    while v%z==0:v//=z
    return v

def run(i):
    Q=2*t**i-1
    assert H//Q<(-H)%t**i # external q
    base=X*H*Q
    capped=B//base
    minval=None;cells=0
    for a in range(2,5200,2):
        if p**(a-1)*s>capped:break
        for b in range(2,5200,2):
            if p**(a-1)*s**(b-1)>capped:break
            S,T=sig(p,a),sig(s,b)
            if any(S*T%v==0 for v in (7,19)):continue # canonical absences
            J=strip(strip(S*T,11),t)
            from Price import kids
            fs=set(kids(p,a)+kids(s,b));assert all(d<Q and d not in (11,t,p,s) for d in fs)
            U=lcm(H*J,p**a*s**b*prod(d*d for d in fs))
            if gcd(U,H)!=H:raise AssertionError
            # q>sigma(p^a),sigma(s^b) means neither output meets q.
            assert max(S,T)<Q
            cells+=1
            if minval is None or U<minval:minval=U
            if X*U*Q<=B:return False,(a,b)
    return True,(cells, (len(str(X*minval*Q))-1 if minval else None))
if __name__=='__main__':
    for i in range(26,39):
        ans=run(i);print(i,ans);assert ans[0]==(i>=34)
