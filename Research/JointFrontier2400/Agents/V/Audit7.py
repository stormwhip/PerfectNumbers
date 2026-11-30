"""Scoped audit: assume the exterior source inequality in LargeRoots.md (1)."""
from math import gcd,isqrt,prod
from VerifyFixed import v,prime64,sg
A=sg(7,906);K=10**55
BIG=398341412240537151131351
# Large divisors are hints only; never assume unknown cofactor prime or squarefree.
POOL=[128011456717,87415373,2141993519227,4499415031,1354343,82244999,461561,123518407,1359997,10175728663,BIG,4494621011,7639721,941727139]

from functools import cache
from pathlib import Path
import json
pack=json.loads((Path(__file__).resolve().parents[2]/'Seven13.json').read_bytes())
@cache
def cert(p):
    if p==2:return True
    if p<2**64:return prime64(p)
    fs=pack['factors'].get(str(p)) if p!=5765873397908981449919023 else {2:1,3:4,7:3,18647494153:1,5564619689:1}
    assert fs;F=prod(int(r)**h for r,h in fs.items());return F**2>p and (p-1)%F==0 and all(int(r)<p and h>0 and cert(int(r)) and any(pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//int(r),p)-1,p)==1 for a in range(2,1000)) for r,h in fs.items())

def main():
    # Single known factor F of BIG-1 above sqrt(BIG) via grouped distinct primes.
    F=[229,547620341,251101831];assert all(prime64(f) for f in F) and (BIG-1)%prod(F)==0 and prod(F)**2>BIG
    for f in F: assert any(pow(a,BIG-1,BIG)==1 and gcd(pow(a,(BIG-1)//f,BIG)-1,BIG)==1 for a in range(2,150))
    assert all(p==BIG or prime64(p) for p in POOL)
    n=200000;flag=bytearray([1])*(n+1);flag[:2]=bytes(2)
    for i in range(2,isqrt(n)+1):
        if flag[i]:flag[i*i::i]=bytes((n-i*i)//i+1)
    ps=[p for p in range(3,n) if flag[p]];exterior=[p for p in ps+POOL if p!=7 and A%p]
    assert 579125*10**2400 < 7**2718*10**111
    assert 13*6*57>2*9*5*49 # I(3^2)I(5)I(7^2)
    for h,cut,fac,exp in [(21,800,1,19),(17,20000,4,13),(13,200000,49,11)]:
        assert cut**exp>fac*K
        cnt=[0,0,0];rem=[]
        for q in ps:
            if q%4!=1 or q>=cut:continue
            S=sg(q,h);den=7**(2*v(S,7));lhs=q**h
            if lhs>K*den:cnt[0]+=1;continue
            if not S%19 or not (q*S)%15:cnt[1]+=1;continue
            used=set(p for p in exterior if S%p==0);assert q not in used
            if h==13:
                candidates=pack['hints'].get(str(q),[])+([5765873397908981449919023] if q==18521 else [])
                assert all(p not in (q,7) and cert(p) and S%p==0 and A%p for p in candidates);used.update(candidates)
            for p in used:
                lhs*=p*p
                if p%7 in (2,4):den*=7**(2*v(p*p+p+1,7))
            if lhs>K*den:cnt[2]+=1;continue
            if h==13 and q in (13,17):
                p={13:5229043,17:22796593}[q];assert p in used and p%7==1
                assert lhs*p**4>49*K*den
                for a in [2,4]:
                    Y=sg(p,a);W={r for r in exterior+[72577051,3397364629] if Y%r==0 and A%r and r not in used|{q,7}};assert all(cert(r) for r in W)
                    D=sum(v(r*r+r+1,7) for r in W if r%7 in (2,4));assert lhs*p**(a-2)*prod(W)**2>K*den*49**D
                cnt[2]+=1;continue
            rem.append(q)
        print(h,cnt,'left',rem);assert not rem
if __name__=='__main__':main()
