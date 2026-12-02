"""Exact axis v31(q+1)>0, v3229(q+1)=0 at Euler exponent nine."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin61 import X,Y,D,P,S,B,prime,value,sha256
from VerifyOrigin09Layer import sg


def census():
    # v31(sigma)=v31(q+1), v3229(sigma)=0, by LTE and the two order tests.
    assert gcd(10,S-1)==2 and gcd(10,P*S)==1
    assert [r for r in range(1,11) if sg(r,9)%11]==[1]
    res=[];G=B**40*2**594
    for i in range(1,269):
        m=P**i;F=X**40*D**5*(Y//m)**78
        L=max(10**8+1,2*m-1)
        # Strictly excludes the whole high side, including any internal base.
        assert F*10**1680*L**315>G,i
        # Small q is necessarily outside both rough blocks.
        if 2*m-1>10**8 or F*(2*m-1)**360>G:continue
        for lo,hi,tax in [(61,200196,1),(200197,10**8,10**18)]:
            l=0;u=hi+1;cap=G//(F*tax**40)
            if hi**360<=cap:l=hi
            else:
                while l+1<u:
                    k=(l+u)//2
                    if k**360<=cap:l=k
                    else:u=k
            M=2*m;step=22;residue=pow(m,-1,11);residue+=11*(residue%2==0)
            k0=max(1,(lo+M)//M);a=residue+step*max(0,(k0-residue+step-1)//step)
            for k in range(a,(l+1)//M+1,step):
                if gcd(k,7*11*19*P*S)>1:continue
                q=M*k-1
                if gcd(q,P*S*7*11*19)>1 or not prime(q):continue
                z=sg(q,9)
                if gcd(z,7*11*19)>1:continue
                assert value(z,P)==i and z%S
                res.append((q,i))
    return sorted(res)


def main():
    if not __debug__:raise SystemExit('Assertions required')
    rows=census();print('exact axis census',len(rows),flush=True)
    d=json.loads((H/'Axis31NineFactors.json').read_bytes());assert set(d['roots'])=={str(q) for q,i in rows}
    @cache
    def check(p):pocklington(p,d['cert'].get(str(p),[]));return True
    @cache
    def f(i):return X**40*D**5*(Y//P**i)**78
    g=B**40*2**594;least_n=least_d=None
    left=[]
    for j,(q,i) in enumerate(rows,1):
        if j%2000==0:print('checked',j-1,flush=True)
        R=d['roots'][str(q)];assert gcd(q,X*D)==1 and len(set(R))==len(R) and sg(q,9)%prod(R)==0
        assert all(check(p) and gcd(p,X*D*q*7*11*19)==1 for p in R)
        w=prod(N(p) for p in R);n=f(i)*q**360*w.numerator**2;dd=2**594*w.denominator**2
        if n<=g*w.denominator**2:left.append(q);continue
        if least_n is None or n*least_d<least_n*dd:least_n,least_d=n,dd
    assert left==d['residual']
    print('PASS axis 31 alpha 9 census',len(rows),'closed',len(rows)-len(left),'residual',left,'floor',(len(str(least_n//least_d))-1)//40,flush=True)

if __name__=='__main__':main()
