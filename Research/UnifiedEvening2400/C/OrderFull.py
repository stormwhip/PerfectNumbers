"""Joint height-aware four-axis enumeration for ANY internal exponent."""
import sys,json
from pathlib import Path
from functools import cache
from math import gcd,lcm,prod,isqrt
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SquarePairs import P,CAP,H,divisors
B=10**2400; X=prod(p**h for p,h in zip(P,H)); R=B//X

def fits(x,d):
    if x<=1:return True
    return (x.bit_length()-1)*(d-1)<=R.bit_length() and x**(d-1)<=R

@cache
def height(d):
    if d<=2:return R
    lo,hi=0,1<<((R.bit_length()+d-2)//(d-1))
    while hi-lo>1:
        m=(hi+lo)//2
        if m**(d-1)<=R:lo=m
        else:hi=m
    return lo

def pf(d):return [p for p in range(2,d+1) if d%p==0 and all(p%j for j in range(2,isqrt(p)+1))]
@cache
def generator(p,d):
    facts=pf(d); a=1
    while True:
        a+=1; y=pow(a,(p-1)//d,p)
        if all(pow(y,d//q,p)!=1 for q in facts):return y
@cache
def alternatives(p,e):
    if e==0:return [(1,0)]
    out=[];s=p**e
    for d in range(2,3027):
        if (p-1)%d: continue
        g=pow(generator(p,d),p**(e-1),s);r=1
        for k in range(1,d):
            r=r*g%s
            if gcd(k,d)==1 and fits(r,d):out.append((d,r))
    return out

def run(sources=None):
    assert X*3**3026>B or (X*5**3026>B and all(pow(3,(p-1)//((p-1)&-(p-1)),p)!=1 for p in P))
    out=[]
    for z,h in (sources if sources is not None else zip(P,H)):
        n=(z**(h+1)-1)//(z-1)
        for p in P:
            while n%p==0:n//=p
        maxsmall=1; frontier=tables=0; hits=set()
        for js in product(*(range(k+1) for k in CAP[1:])):
            js=(0,)+js;m=prod(p**e for p,e in zip(P,js));i=0
            while m**3<=n:
                maxsmall=max(maxsmall,m)
                if i==CAP[0]:break
                m*=19;i+=1
            if m**3<=n:continue
            js=(i,)+js[1:]
            if any(e and (m//p)**3>n for p,e in zip(P,js)):continue
            frontier+=1; s=1; rs=[(1,0)]
            for p,e in sorted(zip(P,js),key=lambda pe:pe[0]**pe[1],reverse=True):
                if not e:continue
                v=p**e; inv=pow(s,-1,v);nxt=[]
                for (d,x),(f,y) in product(rs,alternatives(p,e)):
                    g=lcm(d,f)
                    if g>3026:continue
                    r=x+s*((y-x)*inv%v)
                    if fits(r,g):nxt.append((g,r))
                rs=nxt;s*=v
            assert m==s
            for g,r in rs:
                tables+=1
                top=height(g)
                if r+20*s>top:
                    hits.update(d for d in range(r,top+1,s) if n%d==0)
                else:hits.update(divisors(n,s,r,fast=True,limit=top))
        assert not hits,hits
        out.append(dict(source=z,frontier=frontier,tables=tables,J_regular=maxsmall))
    # Order-one contributions and LTE length shifts have product at most length;
    # 19 is the only target not exceeding 3026, with 19^2<=3026<19^3.
    cap=361*max(row['J_regular'] for row in out);assert cap**4<10**374
    return dict(blocks=out,J_upper=cap)
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
