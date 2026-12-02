"""Exact positive/zero Euler-return CRT census for origin exponent 17."""
from pathlib import Path
from functools import cache
from math import gcd,prod
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin61 import X,Y,D,P,S,B,prime,value,sha256
F=X**60*D**5*Y**117;G=B**60*2**891

@cache
def cap(i,j,a):
    power=60*a;T=G*(P**i*S**j)**117//F
    lo=0;hi=1<<((T.bit_length()+power-1)//power)
    while lo+1<hi:
        m=(lo+hi)//2
        if m**power<=T:lo=m
        else:hi=m
    assert lo**power<=T<hi**power
    return lo

@cache
def lifts(p,k,e):
    if k==1:return [r for r in range(2,p-1) if pow(r,e,p)==1]
    m=p**(k-1);n=m*p;out=[]
    for r in lifts(p,k-1,e):
        w=pow(r,e,n)-1;assert w%m==0;r1=r+m*(-(w//m)*pow(e*pow(r,e-1,p),-1,p)%p)
        assert pow(r1,e,n)==1;out.append(r1)
    return out


def branches(a,small):
    def crt(r,m,s,t):return r+m*((s-r)*pow(m,-1,t)%t)
    E=a+1;tail=10**12
    assert gcd(E,P*S)==1 and F*tail**(55*a-234)>G*(P*P*S*S*E)**117
    assert X*10**(1000*a)>B
    # Exact residue filter for the two effective canonical banned primes.
    m0=4*7*19;classes=[r for r in range(1,m0,4) if gcd(r,7*19)==1 and all(sum(pow(r,k,p) for k in range(E))%p for p in (7,19))]
    q0=min([1001,*small]);rows=[]
    maxheight=lambda p,cap:min(cap,(tail**E-1).bit_length()//(p.bit_length()-1))
    for i in range(1+maxheight(P,268)):
        m=P**i;u=lifts(P,i,E) if i else [0]
        if not u or min(u)>=tail:continue
        for j in range(1+maxheight(S,101)):
            n=S**j;v=lifts(S,j,E) if j else [0]
            if not v or min(v)>=tail:continue
            T=min(tail-1,cap(i,j,a))
            if T<max(q0,min(u),min(v)):continue
            d=m0*m*n
            for r0 in classes:
                for r in u:
                    a0=crt(r0,m0,r,m) if i else r0
                    for t in v:
                        b=crt(a0,m0*m,t,n) if j else a0
                        for q in range(b+d*max(0,(q0-b+d-1)//d),T+1,d):
                            if q<1001 and q not in small:continue
                            if gcd(q*(q+1),P*S*11*7*19)>1:continue
                            sg=(q**E-1)//(q-1)
                            if sg%11==0 or value(sg,P)!=i or value(sg,S)!=j or not prime(q):continue
                            rows.append((q,i,j))
    rows.sort();assert len(rows)==len({q for q,i,j in rows})
    return rows


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    a=17;theory=H.parent/'DualKeyBreakthrough2400/Theory';sys.path.insert(0,str(theory));from RealAxis import banks,getk
    b=banks(39,20);assert (getk(b,268,101)+15)//16==297
    # The 1/8 reserve excludes internal Euler bases at this exponent even with
    # the inherited loose Nielsen return bound (needed before exterior pricing).
    R=10**11+1
    assert X**40*D**5*Y**78*R**(35*a-156) > B**40*2**594*(P*P*S*S*(a+1))**78
    raw=(theory/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,r in json.loads(raw)['small_q_live'].items() if a in r];assert not small
    rows=branches(a,small);assert len(rows)==1441
    d=json.loads((H/'Origin17Factors.json').read_bytes());assert d['roots'].keys()=={str(q) for q,i,j in rows}
    @cache
    def check(r):pocklington(r,d['cert'].get(str(r),[]));return True
    floor=10**6
    for q,i,j in rows:
        z=(q**18-1)//(q-1);r=d['roots'][str(q)];assert r and len(r)==len(set(r))
        assert z%prod(r)==0 and all(check(p) and gcd(p,q*X*D*7*11*19)==1 for p in r)
        m=P**i*S**j;assert Y%m==0 and gcd(q,X*D)==1
        n0=(getk(b,268-i,101-j)+15)//16;assert n0<=297
        w=prod(N(p) for p in r)
        n=X**60*D**5*(Y//m)**117*q**1020*w.numerator**3;dd=2**(3*n0)*w.denominator**3
        assert n>B**60*dd,q
        floor=min(floor,(len(str(n//dd))-1)//60)
    print('PASS origin exponent 17; excluded',len(rows),'exact bases; strict floor',floor,'remaining alpha <=13',flush=True)

if __name__=='__main__':main()
