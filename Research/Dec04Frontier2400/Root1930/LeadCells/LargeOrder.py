"""Fixed Euler, arbitrary (including >64-bit) authenticated target; small affordable orders only.
No factorization of target-1 needed. Distinct-base rational rebates, no probable prime acceptance.
"""
from fractions import Fraction
from functools import cache
from math import gcd,isqrt,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));import Replay as R

@cache
def registry():return R.load_registry(R.HERE/'Registry.json')

@cache
def factors(d):return tuple(t for t in range(2,d+1) if d%t==0 and all(t%u for u in range(2,isqrt(t)+1)))

@cache
def generators(p,d):
    assert (p-1)%d==0
    for b in range(2,4097):
        w=pow(b,(p-1)//d,p)
        if pow(w,d,p)==1 and all(pow(w,d//t,p)!=1 for t in factors(d)):break
    else: raise ValueError('no generator found')
    return tuple(pow(w,j,p) for j in range(1,d+1) if gcd(j,d)==1)

@cache
def lift(p,d,j):
    if j==1:return generators(p,d)
    m=p**(j-1); n=m*p
    return tuple((z-((pow(z,d,n)-1)//m)*pow(d*pow(z,d-1,p),-1,p)*m)%n for z in lift(p,d,j-1))

def possible(r,exclude):return r>=3 and r%2 and r not in exclude and all(r==t or r%t for t in (3,5,7,11,13,17,19,23,29,31,37,41,43))

def power_le(r,h,cap):return (r.bit_length()-1)*h<cap.bit_length() and r**h<=cap

def one(p,deficit,cap,exclude):
    # Fixed Euler elsewhere. For each ordinary r^a with a positive contribution j,
    # either r^a >= p^(2j), or r < p^j and the positive residue is exactly r.
    assert 3**(cap.bit_length()+1)>cap and p>cap.bit_length()+1 and p in exclude
    # cap.bit_length() bounds all allowed a+1 (r>=3).
    bad={}; stages=0
    for d in range(3,cap.bit_length()+1,2):
        if not power_le(3,d-1,cap):break
        if (p-1)%d:continue
        for j in range(1,deficit+1):
            n=p**j;z=lift(p,d,j);stages+=1
            if not power_le(min(z),d-1,cap):break
            for r in z:
                if possible(r,exclude) and power_le(r,d-1,min(cap,n*n-1)):
                    bad[r]=max(bad.get(r,Fraction(1)),Fraction(n*n,r**(d-1)))
    return bad,stages

def fixed(f,h):
    rows={19:30,R.T:f,R.SECOND[f]:h};assert sum(e%2 for e in rows.values())==1 and all(not(e%2) or p%4==e%4==1 for p,e in rows.items())
    assert all(registry()(p) for p in rows)
    X=prod(p**e for p,e in rows.items());sigma=prod(R.C.sigma(p,e) for p,e in rows.items());cap=R.B//X
    answers=[]
    for p,e in rows.items():
        if p<=cap.bit_length()+1:continue
        j=e-R.C.valuation(sigma,p)
        if j<=0 or p**(2*j)<=cap:continue
        bad,stages=one(p,j,cap,set(rows));loss=prod(bad.values(),start=Fraction(1));
        if p**(2*j)*loss.denominator>cap*loss.numerator:
            answers.append((str(p),j,len(bad),stages,len(str(X*p**(2*j)*loss.denominator//loss.numerator))-1))
    return answers

if __name__=='__main__':
    import json
    rest=json.loads((R.HERE/'Receipt.jsonl').read_text().splitlines()[-1])['open_seconds'];ans=[]
    for f in (1,18):
        for h in rest[str(f)]:
            if f!=1 and h%2!=1:continue
            z=fixed(f,h)
            if z:ans.append((f,h,z));print(f,h,z,flush=True)
    print('TOTAL',len(ans))
