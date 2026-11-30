"""For the proven external, linear Euler, bind its ordinary emitter's output length to a large fixed target with a shared actual row."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Joint156 import *

def run():
    L=json.loads((H/'Outer156.json').read_bytes()); bank={}
    for z,k,u,v in A.enum(p,t,155,45,2,6):
        if isqrt(z)**2==z or z in fix or X*D*(z**k//gcd(z**k,D))>B:continue
        bank[z]=max(bank.get(z,F(1)),F(p**(2*u)*t**(6*v),z**k))
    V=X*p**310*t**270/prod(bank.values(),start=F(1));a,b=V.numerator,V.denominator
    # Exact p^L subgroup lower bounds for all potential r, for simultaneous ordinary root supply. Include only affordable odd orders and their length shifts.
    from functools import cache
    @cache
    def roots(q,dep,o):return root_levels(q,o,dep)[-1][-1] if dep and o>1 else (1,)
    op=[o for o in divisors(p-1) if o%2 and o>1];ot=[o for o in divisors(t-1) if o%2 and o>1 and o<=B.bit_length()]
    @cache
    def bound(u,v):
        if not (u or v):return 1
        best=B+1
        for lengthp in ([0,1] if u else [0]):
            for x in ([1] if u==lengthp else op):
                # If u=0 then impose no order constraint; if u=1 and lengthp=1, r=1 mod p or higher base? exact nontrivial order also allows LTE plus zero basic depth only when ord=1.
                up=u-lengthp
                for y in ([1] if not v else ot):
                    e0=lcm0(x,y)*(p if lengthp else 1)-1
                    if e0<2:e0=2
                    if X*5**min(e0,4000)>B or e0>4000:continue
                    M=p**up if up else (p if lengthp else 1);N=t**v
                    # Pair cost r^e0; treat missing target roots modulo1 as zero; minima of independent congruence classes yield safe bound.
                    rp=min(roots(p,up,x)) if up else (p+1 if lengthp else 1);rt=min(roots(t,v,y)) if v else 1
                    z=max(5,rp,rt)
                    if (z.bit_length()-1)*e0>B.bit_length() or z**e0>=best:continue
                    # Here enumeration of true joint classes can pay a much larger floor than two independent estimates.
                    for C1 in (roots(p,up,x) if up else (1,)):
                        for C2 in (roots(t,v,y) if v else (1,)):
                            rr=C1+M*((C2-C1)*pow(M,-1,N)%N);rr=max(1,rr);rr+=((5-rr+M*N-1)//(M*N))*(M*N) if rr<5 else 0
                            if rr%2==0:rr+=M*N
                            if (rr.bit_length()-1)*e0>=B.bit_length():continue
                            best=min(best,rr**e0)
        return best
    C0={1093:(77,52,37,25),2035349:(48,32,23,16)};cuts=[]
    for i,j in L:
        m=p**i*t**j;tar=p**(2*i)*t**(6*j);q0=2*m-1
        for k in range(1,1000,2):
            q=2*m*k-1
            if gcd(k,prod(BAN)*p*t)==1 and all(q%z for z in SMALL):break
        good=False
        for center,idx,Z in [(0,0,1),*blocks]:
            inside=center!=0;K=X*D*q;O=r0 if inside else r0*r0
            if inside:
                Y=p**i if center==p else t**j;W=center**idx
                if K*r0*Y*q>B*max(W,q)*(W//Y+4):continue
            for u in range(156-i):
                if inside and u>=C0[center][0]:break
                for v in range(46-j):
                    if inside and v>=C0[center][2]:break
                    G=p**u*t**v;P0=max((2*q*G+2)//3,bound(u,v))
                    if K*O*P0>B*Z:continue
                    if inside and (u>=C0[center][1] or v>=C0[center][3]) and (K*O)**2*P0>B**2:continue
                    if a*q*P0>b*B*tar*p**(2*u)*t**(6*v):continue
                    good=True;break
                if good:break
            if good:break
        if good:cuts.append((i,j))
    print('joint possible emitters',len(cuts),min(j for i,j in cuts),flush=True);return cuts
from math import lcm as lcm0
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);x=json.loads(json.dumps(run()));path=H/'Exterior156.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
    else:assert x==json.loads(path.read_bytes())
