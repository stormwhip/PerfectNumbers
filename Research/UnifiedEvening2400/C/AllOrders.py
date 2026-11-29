"""Cap each axis of every possible internal component, not just squares."""
import json,sys
from math import prod,gcd
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SquarePairs import P,CAP,H,divisors

def prime_factors(d):
    return [q for q in range(2,d+1) if d%q==0 and all(q%j for j in range(2,int(q**.5)+1))]

def run():
    X=prod(p**h for p,h in zip(P,H)); B=10**2400
    h=0
    while X*3**h<=B:h+=1
    # h now exceeds the maximum exponent, so it bounds the length.
    out=[]
    for z,e in zip(P,H):
        n=(z**(e+1)-1)//(z-1)
        for p in P:
            while n%p==0:n//=p
        bounds=[]; counts=[]; positions=[]
        for p,cap in zip(P,CAP):
            s=p; K=1
            while s**3<=n:s*=p;K+=1
            amax=0; tests=0; ds=set(); orders=[]
            for d in range(1,h+1):
                if (p-1)%d:continue
                loss=0
                while d*p**(loss+1)<=h:loss+=1
                if d==1:amax=max(amax,loss);continue
                if K+loss>cap:amax=max(amax,cap); continue
                # x=x0 mod s with exact order d; if x0 cannot fit the
                # maximum actual component height there is no need to list divisors.
                a=1; facts=prime_factors(d)
                while True:
                    a+=1;g=pow(a,(p-1)//d,p)
                    if all(pow(g,d//q,p)!=1 for q in facts):break
                g=pow(g,p**(K-1),s); assert pow(g,d,s)==1 and all(pow(g,d//q,s)!=1 for q in facts)
                r=1;orders.append(d)
                for j in range(1,d):
                    r=r*g%s
                    if gcd(j,d)!=1:continue
                    if r.bit_length()>1 and (r.bit_length()-1)*(d-1)>(B//X).bit_length():continue
                    if r**(d-1)>B//X:continue
                    tests+=1; ds.update(divisors(n,s,r))
                amax=max(amax,K-1+loss)
            assert not ds,ds
            bounds.append(min(cap,amax));counts.append(tests);positions.append(orders)
        out.append(dict(source=z,axis_caps=bounds,order_tables=counts,orders=positions,J_upper=prod(p**a for p,a in zip(P,bounds))))
    assert max(d['J_upper'] for d in out)<10**374
    return dict(max_length=h,blocks=out)
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
