"""Exact origin Euler exponent 29: residue-dependent monotone tails and seven roots."""
import sys
from pathlib import Path
from math import isqrt
from functools import cache
import json
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyOrigin61 import X,Y,D,P,S,B,net,value,prime,gcd,sha256


CERT={617:3436863168626841721,4621:5685168236798101,6469:1751522596171661,
      7393:3186740894641,8009:822789892305181,8317:908192291,8933:237730562625618991}


def sigma(q):
    return (q**30-1)//(q-1)


def flow(q,t):
    if q%t==1:return value(30,t)
    if pow(q,30,t)!=1:return 0
    e=1
    while pow(q,30,t**(e+1))==1:e+=1
    return e


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    base=H.parent/'DualKeyBreakthrough2400/Theory'
    sys.path.insert(0,str(base));from RealAxis import banks,getk
    loss=(getk(banks(39,20),268,101)+15)//16;assert loss==297
    T=980200;limit=B**60<<(3*loss);fixed=X**60*D**5
    assert X*10**29000>B and 55*29>234
    assert fixed*Y**117*T**(55*29-234)>limit*(P*P*S*S*30)**117
    raw=(base/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    assert [int(q) for q,a in json.loads(raw)['small_q_live'].items() if 29 in a]==[617]
    @cache
    def cap(i,j):
        m=P**i*S**j;assert Y%m==0
        target=limit//(fixed*(Y//m)**117)
        lo,hi=0,T
        while lo+1<hi:
            md=(lo+hi)//2
            if md**1740<=target:lo=md
            else:hi=md
        assert lo**1740<=target<hi**1740
        return lo
    primes=bytearray(b'\1')*T;primes[0:2]=b'\0\0'
    for d in range(2,isqrt(T-1)+1):
        if primes[d]:primes[d*d::d]=b'\0'*((T-1-d*d)//d+1)
    candidates={617}
    for q in range(1001,T,4):
        if not primes[q] or gcd(q*(q+1),P*S*7*11*19)>1 or any(flow(q,t)>0 for t in (7,11,19)):continue
        if q<=cap(flow(q,P),flow(q,S)):candidates.add(q)
    assert candidates==CERT.keys()
    for q,r in CERT.items():
        s=sigma(q);m=P**value(s,P)*S**value(s,S)
        assert prime(q) and prime(r) and gcd(r,X*D*q*7*11*19)==1 and s%r==0
        price=net(r,2,set())[0]
        n=fixed*q**1740*(Y//m)**117*price.numerator**3;d=2**(3*loss)*price.denominator**3
        assert n>B**60*d
        print('PASS origin',q,29,'floor',(len(str(n//d))-1)//60,flush=True)
    print('PASS full exponent 29; origin alpha <=25 after full prior layers',flush=True)

if __name__=='__main__':main()
