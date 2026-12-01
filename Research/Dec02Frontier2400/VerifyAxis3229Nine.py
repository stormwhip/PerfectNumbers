"""Exact axis v3229(q+1)>0, v31(q+1)=0, including cross-return at alpha=9."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin61 import X,Y,D,P,S,B,prime,value
from VerifyOrigin09Layer import sg


def root(n,e):
    a=0;b=1<<((n.bit_length()+e-1)//e)
    while a+1<b:
        m=(a+b)//2
        if m**e<=n:a=m
        else:b=m
    return a


def census():
    assert gcd(10,S-1)==2 and gcd(10,P*S)==1
    assert [r for r in range(1,11) if sg(r,9)%11]==[1]
    F=X**40*D**5*Y**78;G=B**40*2**594
    ans=[];internal=[]
    for j in range(1,102):
        M=2*S**j;C=G*(P*P*10*S**j)**78//F
        T=root(C//10**1680,237)
        L=max(10**11+1,M-1)
        if L<=T:
            # Any internal base is at least the roughness threshold. Test each
            # such multiplier in the truncated monotone Nielsen interval.
            for k in range(max(1,(L+M)//M),(T+1)//M+1):
                q=M*k-1
                if k%2 and gcd(k,7*11*19*P*S)==1 and (q+1)%P and gcd(sg(q,9),7*11*19)==1 and D%q==0:internal.append((q,j))
        for lo,tax,hi in [(6457,1,200196),(200197,10**18,10**8),(10**8+1,10**42,10**11-1)]:
            cap=min(hi,root(C//tax**40,282))
            k0=max(1,(lo+M)//M);k=pow(S**j,-1,11);k+=11*(k%2==0);k+=22*max(0,(k0-k+21)//22)
            for r in range(k,(cap+1)//M+1,22):
                if gcd(r,7*11*19*P*S)>1:continue
                q=M*r-1
                if gcd(q*(q+1),P*7*11*19)>1 or q%S==0 or not prime(q):continue
                z=sg(q,9)
                if gcd(z,7*11*19)>1:continue
                i=value(z,P);assert value(z,S)==j
                if F*q**360*tax**40<=G*(P**i*S**j)**78:ans.append((q,i,j))
        assert root(C//10**1680,282)<L
    assert internal==[]
    return sorted(ans)


def main():
    if not __debug__:raise SystemExit('Assertions required')
    rows=census();d=json.loads((H/'Axis3229NineFactors.json').read_bytes());assert set(d['roots'])=={str(q) for q,i,j in rows}
    @cache
    def check(p):pocklington(p,d['cert'].get(str(p),[]));return True
    @cache
    def f(i,j):return X**40*D**5*(Y//(P**i*S**j))**78
    g=B**40*2**594;least_n=least_d=None;left=[]
    for q,i,j in rows:
        R=d['roots'][str(q)];assert gcd(q,X*D)==1 and len(R)==len(set(R)) and sg(q,9)%prod(R)==0
        assert all(check(p) and gcd(p,X*D*q*7*11*19)==1 for p in R)
        w=prod(N(p) for p in R);n=f(i,j)*q**360*w.numerator**2;dd=2**594*w.denominator**2
        if n<=g*w.denominator**2:left.append(q);continue
        if least_n is None or n*least_d<least_n*dd:least_n,least_d=n,dd
    assert left==d['residual']
    print('PASS axis 3229 alpha 9 census',len(rows),'closed',len(rows)-len(left),'residual',left,'floor',(len(str(least_n//least_d))-1)//40,flush=True)

if __name__=='__main__':main()
