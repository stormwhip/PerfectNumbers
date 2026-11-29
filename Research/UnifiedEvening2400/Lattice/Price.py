"""Force nonsupplying ordinary rows, with exact Lucas proof for two descendants."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Ordinary import *
from functools import cache
@cache
def prime(n):
    if n<=10**9:return n>=2 and all(n%k for k in range(2,isqrt(n)+1))
    data={35204142711194808140791:(14,[2]+[3]*4+[5,7,11,13,23,53,1021,29921,1165921]),2290569831247963921:(13,[2]*4+[3,5,337,1621,449093,38903]),3466647813956473240907285593:(5,[2]*3+[3]*2+[7,1621,38903,504468169,216211759]),324980658091:(11,[2]+[3]*4+[5,11,23,53,29921])}
    if n not in data:return False
    g,fs=data[n];return prod(fs)==n-1 and all(prime(v) and gcd(pow(g,(n-1)//v,n)-1,n)==1 for v in set(fs)) and pow(g,n-1,n)==1
@cache
def inert(x):
    # every actual nonfixed ordinary length < 5100; orders 1 handled too.
    v=1
    for _ in range(1,5101):
        v=v*x%t
        if v==1:return False
    return True
S1={4:[2290569831247963921],6:[3466647813956473240907285593],10:[1871],12:[1042523,864189197]};S2={2:[3,324980658091],4:[5,15101,319780511,3578794061],6:[152377]}
@cache
def kids(z,h):
    fs=[d for d in (S1 if z==p else S2).get(h,[]) if prime(d) and inert(d)]
    assert all(sig(z,h)%d==0 for d in fs) and len(set(fs))==len(fs);return fs

def check(i):
    q=2*t**i-1
    # For ordinary prime atoms, the only recorded loss is a nonprime square 121.
    floor=X*q*t**(2*(51-i));ex=[]
    assert inert(p) and inert(s) and 3**5099>B
    for a in range(2,5100,2):
        if floor*p**a*s**2>B:break
        for b in range(2,5100,2):
            mass=floor*p**a*s**b
            if mass>B:break
            if any(sig(p,a)*sig(s,b)%v==0 for v in (7,19)):continue
            fs=set(kids(p,a)+kids(s,b));assert not fs.intersection([11,t,p,s]) and all(d<q for d in fs)
            mass*=prod(d**2 for d in fs)
            u=324980658091;v=35204142711194808140791
            if u in fs:
                assert sig(u,2)%v==0 and prime(v) and inert(v) and v not in fs|{11,t,p,s} and v<q
                mass*=min(u**2,v**2) # exponent >=4 or exact square and new compulsory v^2
            if mass<=B:ex.append([a,b])
    return ex
if __name__=='__main__':
    for i in range(12,19):
        e=check(i);print(i,e);assert bool(e)==(i==18)
