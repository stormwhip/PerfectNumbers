"""Independent acceptance of high-multiplicity lattice bands. No LLL or project imports.
Use fixed small-field integer-root obstructions; translate polynomials by Horner shifts.
"""
from pathlib import Path
from math import gcd
from collections import Counter
import json,gzip,sys
H=Path(__file__).resolve().parent.parent/'Lead';A=(7**907-1)//6

def shift(f,x,mod):
    cur=[]
    for a in reversed(f):
        z=[0]*(len(cur)+1);z[0]=a
        for i,b in enumerate(cur):z[i]=(z[i]+b*x)%mod;z[i+1]=(z[i+1]+b)%mod
        cur=z
    return cur

def nointeger(fs,K):
    ff=[]
    for f in fs:
        u=gcd(*f);ff.append([v//u for v in f])
    for p in (2,3,5,7,11,13,17,23,31,47,53,97,103,269,1009,4001):
        # Integers must yield a common value zero even modulo a small prime.
        live=range(p)
        for f in ff:
            g=[z%p for z in reversed(f)];acc=[]
            for x in live:
                y=0
                for b in g:y=(y*x+b)%p
                if not y:acc.append(x)
            live=acc
        if not live:return 'mod '+str(p)
    # Primitive pseudo-remainder sequence; final divisor constant or purely linear root outside [-K,K].
    f,g=ff
    while g:
        while len(f)>=len(g):
            u,v=f[-1],g[-1];k=gcd(u,v);u//=k;v//=k;d=len(f)-len(g);f=[x*v for x in f]
            for i,a in enumerate(g):f[d+i]-=u*a
            while f and not f[-1]:f.pop()
            if f:
                k=gcd(*f);f=[a//k for a in f]
        f,g=g,f
    assert len(f)==1 or len(f)==2 and (f[0]%f[1] or abs(f[0]//f[1])>K);return 'PR sequence'

def main(c,t):
    a=1<<((A.bit_length()+c-1)//c)
    while True:
        b=((c-1)*a+A//a**(c-1))//c
        if b>=a:break
        a=b
    assert a**c<=A<(a+1)**c
    rs=[2,4];m=7
    for j in range(1,t):rs=[r+m*(-((r*r+r+1)//m)*pow(2*r+1,-1,7)%7) for r in rs];m*=7
    M=1814*m;assert gcd(A,M)==1;wits=json.load(gzip.open(H/f'Mult-{c}-{t}.json.gz'));cnt=Counter();idx=0
    for u in rs:
        r=1+1814*((u-1)*pow(1814,-1,m)%m);offset=0
        while r+M*offset<=a:
            hi,w=wits[idx];idx+=1;L=r+M*offset;assert L<=hi<=a;steps=(hi-L)//M
            if steps==0:assert w is None and A%L**c;cnt['single']+=1
            else:
                mid=L+M*(steps//2);K=steps-steps//2;k,fs=w;assert k>=1 and len(fs)==2
                x=mid*pow(M,-1,A)%A;mod=A**k
                for f in fs:
                    v=0
                    for coeff in reversed(f):v=v*K+abs(coeff)
                    assert f[-1] and v<L**(c*k)
                    # f(n) with n=(candidate-mid)/M. Shift to y=n+x, candidate|y.
                    coeffs=shift(f,-x,mod)
                    assert all(z%A**max(0,k-i//c)==0 for i,z in enumerate(coeffs))
                cnt[nointeger(fs,K)]+=1
            offset+=steps+1
    assert idx==len(wits);print('power,depth,bands,root obstruction',c,t,idx,cnt,flush=True)
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);main(*map(int,sys.argv[1:]))
