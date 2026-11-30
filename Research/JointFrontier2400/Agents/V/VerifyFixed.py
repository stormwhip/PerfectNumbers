"""Independent t-only ordinary price; no producer code, tables or numerical logs."""
from math import gcd, prod, isqrt
from pathlib import Path
import json
T=11842464881317660217; B=10**2400

def sg(p,a):return (p**(a+1)-1)//(p-1)
def v(n,p):
    h=0
    while n%p==0:n//=p;h+=1
    return h

def prime64(n): # deterministic Miller--Rabin in [3,2^64) for odd n
    assert 3<=n<2**64 and n%2
    d=n-1;s=v(d,2);d>>=s
    for a in [2,325,9375,28178,450775,9780504,1795265022]:
        if a%n==0:continue
        y=pow(a,d,n)
        if y==1 or any(pow(y,2**j,n)==n-1 for j in range(s)):continue
        return False
    return True

def main():
    assert all(prime64(x) for x in [19,T,409,41,55897]);assert 3**5099>B and T>5100
    orders=[n for n in range(3,5101,2) if (T-1)%n==0];print('orders',orders)
    checked=0
    for n in orders:
        u=pow(2,(T-1)//n,T)
        roots={pow(u,k,T) for k in range(1,n) if gcd(k,n)==1}
        assert pow(u,n,T)==1 and all(pow(u,k,T)!=1 for k in range(1,n))
        for k in range(1,16):
            m=T**k
            assert m**(n-1)>=T**(6*k)
            cutoff=T**(6*k)
            assert all((r.bit_length()-1)*(n-1)>=cutoff.bit_length() or r**(n-1)>=cutoff for r in roots),(n,k)
            checked+=len(roots)
            roots={r+m*(-((pow(r,n,m*T)-1)//m)*pow(n*pow(r,n-1,T),-1,T)%T) for r in roots}
    print('representatives checked',checked)
    manifest=json.loads((Path(__file__).resolve().parents[3]/'UnifiedEvening2400/A/Accepted.json').read_text())
    tails=[[(409,1),(41,2)],[(409,2),(55897,1)],[(409,8),(55897,1)]]
    assert {tuple(map(tuple,ls)) for ls in manifest['even']['16'] if any(h%2 for p,h in ls)}==set(map(tuple,tails))
    for tail in tails:
        path=[(19,432),(T,16)]+tail; X=1; S=1
        for j,(p,a) in enumerate(path):
            assert j==0 or S%p==0
            X*=p**a; S*=sg(p,a)
        d=16-v(S,T);assert d==15 and X*T**(6*d)>B
        print(tail, 'deficit',d,'input floor',len(str(X*T**(6*d)))-1)
if __name__=='__main__':main()
