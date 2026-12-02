"""Reserve and premium cutoffs, exact return CRT and ordinary prices at origin alpha=9."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin17Layer import lifts
from VerifyOrigin61 import X,Y,D,P,S,B,prime,value,sha256


def sg(q,a):return a+1 if q==1 else (q**(a+1)-1)//(q-1)


def census(small,F,G):
    assert gcd(10,S-1)==2 and 10%S and 10%P
    # LTE and Nielsen only at 31, since 3229 cannot receive at this origin.
    # First use the internal-safe 7/8 Euler exponent; once exterior use the full one.
    R=10**11+1
    assert F*10**1680*R**237>G*(P**2*10)**78
    assert F*10**1680*(10**8+1)**282>G*(P**2*10)**78
    r8=lifts(P,8,10);assert min(r8)>10**8
    @cache
    def cap(i,tax):
        Z=G*P**(78*i)//(F*tax**40);a,b=0,1<<((Z.bit_length()+359)//360)
        while a+1<b:
            v=(a+b)//2
            if v**360<=Z:a=v
            else:b=v
        assert a**360<=Z<b**360
        return a
    assert [r for r in range(1,11) if sg(r,9)%11]==[1]  # sigma polynomial at 1 =10
    out=[]
    for i in range(8):
        m=P**i;step=44*m
        for r0 in (lifts(P,i,10) if i else [0]):
            r=1+44*((r0-1)*pow(44,-1,m)%m) if i else 1
            for lo,hi,tax in [(1001,200196,1),(200197,10**8,10**18)]:
                hi=min(hi,cap(i,tax));first=r+step*max(0,(lo-r+step-1)//step)
                for q in range(first,hi+1,step):
                    if gcd(q*(q+1),7*19*P*S)>1 or not prime(q):continue
                    y=sg(q,9)
                    if gcd(y,7*11*19*S)==1 and value(y,P)==i:out.append((q,i))
    out.extend((q,value(sg(q,9),P)) for q in small);out.sort()
    assert len(out)==len({q for q,i in out})==42589
    return out


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    t=H.parent/'DualKeyBreakthrough2400/Theory';sys.path.insert(0,str(t));from RealAxis import banks,getk
    u=(getk(banks(39,20),268,101)+15)//16;assert u==297
    F=X**40*D**5*Y**78;G=B**40*2**(2*u)
    raw=(t/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,r in json.loads(raw)['small_q_live'].items() if 9 in r];assert small==[89,353,397,617,661]
    rows=census(small,F,G);d=json.loads((H/'Origin09Factors.json').read_bytes());roots=d['roots'];pc=d['cert']
    assert roots.keys()=={str(q) for q,i in rows}
    @cache
    def check(r):pocklington(r,pc.get(str(r),[]));return True
    extra={89:(400291,8,{2:[53411094991],4:[84179152370939408521],6:[6498608321184744899]}),353:(4201,4,{2:[5884201]}),617:(5081,4,{2:[199,129757]})}
    W={i:X**40*D**5*(Y//P**i)**78 for i in {i for q,i in rows}};base_bound=B**40
    floor_num=floor_den=None;left=[]
    for j,(q,i) in enumerate(rows,1):
        if j%5000==0:print('checked',j-1,flush=True)
        s=sg(q,9);r=roots[str(q)];assert gcd(q,X*D)==1 and gcd(q+1,P*S)==1 and value(s,P)==i and gcd(s,7*11*19*S)==1
        assert len(r)==len(set(r)) and s%prod(r)==0 and all(check(p) and gcd(p,X*D*q*7*11*19)==1 for p in r)
        w=prod(N(p) for p in r)
        if q in extra:
            o,h,C=extra[q];assert o in r and C.keys()=={e for e in range(2,h,2) if gcd(sg(o,e),7*11*19)==1}
            prices=[N(o,h)]
            for e,L in C.items():
                assert len(L)==len(set(L)) and not set(L)&{q,*r} and sg(o,e)%prod(L)==0
                assert all(check(p) and gcd(p,X*D*7*11*19)==1 for p in L)
                prices.append(N(o,e)*prod(N(p) for p in L))
            w*=min(prices)/N(o)
        num=W[i]*q**360*w.numerator**2;den=2**(2*u)*w.denominator**2
        if num<=base_bound*den:left.append(q);continue
        if floor_num is None or num*floor_den<floor_num*den:floor_num,floor_den=num,den
    assert left==d['residual']
    print('PASS exact origin alpha=9 census',len(rows),'closed',len(rows)-len(left),'residual',left,'strict floor',(len(str(floor_num//floor_den))-1)//40,flush=True)

if __name__=='__main__':main()
