"""Check order witnesses using 2x2 matrices for multiplication in F_p[sqrt(d)]."""
from pathlib import Path
import json
from math import gcd,prod
from functools import cache
from FifthCheck import prime
P=Path(__file__).resolve().parent.parent/'C'; z=503520251634863227;big=(z**5-1)//(z-1)//45751
@cache
def prove(n=big):
    if n<2**64:return n==2 or prime(n)
    sg,d,fs=json.loads((P/'Plus.json').read_bytes())[str(n)];m=n+sg
    assert sg in [-1,1] and gcd(2*d,n)==1 and all(1<r<n and e>=1 and prove(r) for r,e,_ in fs)
    a=prod(r**e for r,e,_ in fs);assert len({r for r,e,_ in fs})==len(fs) and m%a==0 and (a-1)**2>n
    for r,e,w in fs:
        if sg==-1:assert pow(w,m,n)==1 and gcd(pow(w,m//r,n)-1,n)==1;continue
        den=pow(w*w-d,-1,n);x=(w*w+d)*den%n;y=2*w*den%n;v=(x,y*d,y,x);assert (x*x-d*y*y)%n==1
        def mul(u,v):return tuple(sum(u[2*i+k]*v[2*k+j] for k in range(2))%n for i in range(2) for j in range(2))
        def power(k):
            u=(1,0,0,1)
            for b in bin(k)[2:]:
                u=mul(u,u)
                if b=='1':u=mul(u,v)
            return u
        x,y,z,t=power(m//r);assert power(m)==(1,0,0,1) and gcd(n,gcd(x-1,z))==1
    return True
if __name__=='__main__':
    assert __debug__ and prove() and (z**5-1)//(z-1)==big*45751;print('PASS matrix norm certificate',big)
