"""Standalone exact negative certificate for the 1163 square in reverse-29/H=4."""
from math import isqrt,gcd,prod,lcm
X=31**268*3229**102; A=(31**269-1)//(30*3229); C=(3229**103-1)//3228;B=10**2400
chain=[1163,1353733,19705316011,129433159704359422711,7]

def prime(n):return n>=2 and all(n%k for k in range(2,isqrt(n)+1))
def run():
    x,y,z,w,b=chain
    for n,a,ds in [(x,5,(2,7,83)),(y,5,(2,3,97,1163)),(z,2,(2,3,5,23,631,45259)),(w,6,(2,3,5,23,59,631,45259,12369941))]:
        e=n-1;assert pow(a,e,n)==1
        for p in ds:
            assert prime(p) and gcd(pow(a,(n-1)//p,n)-1,n)==1
            while e%p==0:e//=p
        assert e==1
    assert all((u*u+u+1)%v==0 for u,v in zip(chain,chain[1:]));assert z%4==w%4==3 and A%3==2 and gcd(A,31*3229*C)==1
    # Exclude exceptional y = Euler directly, without requiring precomputed S.
    for q in (3,29,x,y,z,w):
        assert gcd(q,X*A*C)==1
        h=0
        while X*A*C*q**(h+1)<=B:h+=1
        e=1
        for k in range(1,h+2):e=lcm(k,e)
        assert gcd(pow(q,e,A)-1,A)==1
    print('exact forced-ordinary path:',*chain,'; Euler=1353733 excluded')
if __name__=='__main__':
    assert __debug__;run()
