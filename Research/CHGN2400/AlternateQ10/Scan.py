"""Rank exact f16 neighboring heights without claiming any exclusion."""
from collections import Counter
from math import gcd,isqrt,prod
from pathlib import Path
import argparse,json,sys

HERE=Path(__file__).resolve().parent
A_PATH=HERE.parent/'Neighbor186'
sys.path.insert(0,str(A_PATH))
import Replay as A
from Nonlinear184 import nonlinear
V,R,Q46=A.V,A.R,A.Q46
# Proven complete extra factorization of selected tails discovered in the scout.
# For n > 64 bits, each tuple is a squarefree Pocklington product (base 2).
POCK={261968569374120475321751:(1021438429502527,),
      29228211639650804163601:(4886641,24371,7933)}
SPLIT={261968569374120475321751:(261968569374120475321751,),
       459370367502902621399383710760801:(15716677201,29228211639650804163601)}


def prime(n):
    if n not in POCK:return V._prime(n)
    factors=POCK[n];L=prod(factors)
    return (len(set(factors))==len(factors) and all(V._prime(p) for p in factors) and L*L>n
            and (n-1)%L==0 and pow(2,n-1,n)==1
            and all(gcd(pow(2,(n-1)//p,n)-1,n)==1 for p in factors))


def scan(h, *, fval=16, context=False):
    st=V.State(((19,46),(23,h),(4098026841288271,fval),(Q46,10))); ar=V._arithmetic(st)
    B=10**2400;p,w,f=23,9,9
    g=h-V._vp(ar.sigma,p)[0]; C=B//ar.x;H=B//(ar.x*ar.d);U=ar.x//gcd(ar.x,ar.sigma)
    blocks=V._block_partition(st,ar);ex=dict(st.exact)
    A.need(not ar.conflict and not st.euler and g>=1 and H>=1,'unexpected exact seed arithmetic')
    A.need(gcd(ar.x,ar.d)==1 and prod(blocks)==ar.d and
           all(gcd(z,u)==1 for i,z in enumerate(blocks) for u in blocks[:i]),'non-disjoint parity supports')
    env=R.measure(p,g,C,H,ar.d,blocks,ex.keys(),w,f,fixed=True)
    nl=None;fail=None
    try:nl=dict(nonlinear(env,p,w,f,per_window=10_000))
    except R.NotProved as e:fail=str(e)
    oldprice=[]; newprice=[]; splits={}; factors=set(A.FACTORS)
    for z in blocks:
        base=V._completion(st,z,V.MAX_CUT,ordinary_block=True)
        known=[]; rem=z
        for q in V._sieve(10_000):
            if rem%q:continue
            v,rem=V._vp(rem,q);known.append((q,v));factors.add(q)
        if rem in SPLIT:
            listed=SPLIT[rem]
            A.need(prod(listed)==rem and all(prime(p) for p in listed),'bad parity-tail factorization')
            known.extend(Counter(listed).items());factors.update(listed);rem=1
        if rem!=1 and rem.bit_length()<=64 and V._prime(rem):
            known.append((rem,1));factors.add(rem);rem=1
        parity=prod(q for q,v in known if v%2)
        tail=V._completion(st,rem,V.MAX_CUT,ordinary_block=True)
        oldprice.append(base);newprice.append(max(base,parity*tail))
        splits[z]=(known,rem)
    baseline,exact=prod(oldprice),prod(newprice)
    rb,o=env['rebate'],env['exterior_rebate']
    K=H**f*ar.d**(f-1)*rb.numerator*o.numerator**f//(rb.denominator*o.denominator**f)
    m=p**g; weight=p**(w*f)
    raw,best=[],[]
    for j in range(g,-1,-1):
        if not K:break
        M,d=4*m,2*m-1;lower=max(5,d);W0=m//gcd(m,U)
        shared=min(H//W0,(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        for arr,price in ((raw,baseline),(best,exact)):
            _,n=R._progression(lower,min(H//price,shared),d,M)
            if n:arr.append((j,n))
        K//=weight;m//=p
    if context:return st,ar,env,blocks,H,U,exact,factors
    return dict(h=h,H_bits=H.bit_length(),nl=nl,nl_failure=fail,old_ext=sum(n for j,n in raw),ext=sum(n for j,n in best),
                exterior_depths=best,price_gain_bits=(exact//baseline).bit_length()-1,blocks=[(z.bit_length(),z%4,
                v,rem if rem.bit_length()<=210 else f'{rem.bit_length()} bits') for z,(v,rem) in splits.items()])


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',nargs='*',type=int);a=p.parse_args()
    for h in a.heights or (182,180,178,176,174,172,170,168,166,162,160,158,156,154,152,150,148,142,140):
        try:print(json.dumps(scan(h)),flush=True)
        except R.NotProved as e:print(json.dumps(dict(h=h,precondition=str(e))),flush=True)


if __name__=='__main__':main()
