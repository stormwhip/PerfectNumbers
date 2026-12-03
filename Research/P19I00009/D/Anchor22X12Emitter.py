"""Exact emitter-position, order, and lifted-root screen at anchor22/47^12."""
import argparse,json,sys
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ExteriorH6 as V
from PairedPrice import root as generic_root,lift
root=cache(generic_root)
import subprocess

POOL=(53,2237,14050609,71265169)
P=Path(__file__).resolve().parent


def first(lo,z,m):return lo+(z-lo)%m

def crt(a,m,b,n):return a+m*((b-a)*pow(m,-1,n)%n)

@cache
def divisors(x):return tuple(d for d in range(3,x+1,2) if x%d==0)

@cache
def phi(x):return sum(gcd(d,x)==1 for d in range(1,x))

@cache
def returns(r,e,targets):
    z=V.R.C.sigma(r,e)
    return tuple(V.R.C.valuation(z,t) for t in targets)


def necessary_orders(e,hi,q0,M,a,b):
    options=[]
    for d in divisors(e+1):
        if (hi+1)**phi(d)<q0 or gcd(M,d)>1:continue
        k=first(a,pow(M,-1,d),d)
        if k%2==0:k+=d
        if k<=b:options.append(d)
    return options


def price_data(rough_bound):
    V.ROWS.pop(V.P);V.ROWS.pop(137);V.ROWS[V.A]=22;V.ROWS[47]=12;V.TARGETS=(V.S,V.A,V.T)
    X,out,D=V.state(V.ROWS)
    assert prod(POOL)==V.R.C.sigma(47,12) and all(V.K.T.O.owner_registry()(r) for r in POOL)
    prev=V.K.T.ratio;V.K.T.ratio=V.K.admissible_ratio
    try:raw,ref,owners,_,gaps=V.K.T.cost(V.ROWS,V.TARGETS,hints=POOL,details=True)
    finally:V.K.T.ratio=prev
    cols,lows=V.column_data(owners,X,out,D,V.K.admissible_ratio)
    bank=prod(lows.values()); ext=V.B//(X*D)
    parts=[]
    for r,k in [(V.S,7),(V.A,23)]:
        Z=V.strip(V.R.C.sigma(r,k-1),V.ROWS.keys()|owners.keys())
        assert Z%k and Z>1
        assert all(Z%a for a in range(2*k+1,rough_bound,2*k))
        parts.append((Z,k,first(rough_bound,1,2*k),1 if isqrt(Z)**2==Z else rough_bound))
    assert gcd(parts[0][0],parts[1][0])==1 and prod(p[0] for p in parts)==V.strip(D,owners)
    assert raw/ref>V.B
    return X,D,ext,raw,gaps,cols,lows,bank,parts


def feasible_emitters(ix,window,data,limit):
    X,D,ext,raw,gaps,cols,lows,E,parts=data; ts=V.TARGETS; B=V.B
    a,b=window; M=prod(t**j for t,j in zip(ts,ix)); q0=2*M*a-1; qb=2*M*b-1
    cut=raw/B
    solo=min(qb,int(M*M/cut),ext//E)
    named=0
    for r,records in cols.items():
        ordinary=min(z for _,_,_,z in records); other=E//lows[r]
        for u,extra,Z,z in records:
            if any(j+k>g for j,k,g in zip(ix,u,gaps)):continue
            named=max(named,min(solo,ext//(other*extra),int(M*M*ordinary/(cut*z)),Z//((-Z)%M or M)))
    options=[(tuple(v),prod(t**i for t,i in zip(ts,v))) for v in product(*(range(g-j+1) for g,j in zip(gaps,ix)))]
    slots=[(1,0,7,V.B//(X*D*E*prod(p[3] for p in parts)))]
    for Z,k,rough,_ in parts:
        budget=V.B//(X*(D//Z)*E*prod(p[3] for p in parts if p[0]!=Z))
        slots.append((Z,k,rough,budget))
    caps=[]; enumerated=0; loose=0; closed_order=0
    for Z,k,rough,budget in slots:
        cap=0; Hmin=Fraction(2*q0*q0)*cut/(3*M*M); Hmax=(3*budget-1)//(2*q0*q0)
        if Hmin>Hmax or solo<q0:caps.append(0);continue
        wmax=budget//q0
        assert min(*ts,q0)>wmax.bit_length()+1
        relevant=[(v,H) for v,H in options if Hmin<=H<=Hmax]
        for e in range(2,wmax.bit_length()+1,2):
            if rough**e>wmax:break
            hi=root(wmax,e)
            if k:
                pay=ext//(E*q0*prod(p[3] for p in parts if p[0]!=Z))
                if not pay:break
                m=1
                # The actual c=v_r(Z) is in [1,e]. Both exact powers r^c
                # and r^(e-c) are limited: first by Z, second by top-up pay.
                for c in range(1,e+1):
                    bound=root(Z,c)
                    if bound<rough:break
                    if c<e:bound=min(bound,root(pay,e-c))
                    m=max(m,bound)
                hi=min(hi,m)
                if hi<rough:continue
            ds=necessary_orders(e,hi,q0,M,a,b)
            if not ds:closed_order+=len(relevant);continue
            for j,H in relevant:
                lo=max(rough,root((2*q0*H)//3,e)+1)
                upper=min(solo,isqrt(min((3*budget-1)//(2*H),int(3*M*M*H/(2*cut)))))
                if hi<lo or upper<q0:continue
                roots=[]; count=1
                for t,v in zip(ts,j):
                    if not v:continue
                    rr=tuple(r for d in divisors(gcd(t-1,e+1)) for r in lift(t,d,v))
                    if not rr:break
                    roots.append((t**v,rr)); count*=len(rr)
                else:
                    mod=2*k if k else 2
                    # q congruence is checked over the separate multiplier window;
                    # r=1 mod 2k applies only in the overlap slots.
                    stride=H*mod
                    assert gcd(H,mod)==1
                    nc=count*((hi-lo)//stride+1)
                    rec=False
                    if k:
                        clo=(Z+hi-1)//hi; chi=Z//lo
                        nn=count*((chi-clo)//stride+1)
                        if nn<nc:nc=nn;rec=True
                    if nc>limit:
                        cap=max(cap,upper); loose+=1;continue
                    for rs in product(*(rr for _,rr in roots)):
                        val=1; mm=mod
                        for (p,_),ar in zip(roots,rs):
                            if rec:ar=Z*pow(ar,-1,p)%p
                            val=crt(val,mm,ar,p); mm*=p
                        for w in range(first(clo if rec else lo,val,mm),(chi if rec else hi)+1,mm):
                            enumerated+=1
                            if k and Z%w:continue
                            r=Z//w if rec else w
                            if r in V.ROWS or r in cols or r%2==0 or r==5:continue
                            if not k and gcd(r,D)!=1:continue
                            if pow(2,r-1,r)!=1 or returns(r,e,ts)!=j:continue
                            W=r**e; sig=V.R.C.sigma(r,e)
                            if k:
                                # Direct top-up: exact r valuation in the paid
                                # original D, not the entire block budget.
                                topup=r**(e-V.R.C.valuation(Z,r)) if e>=V.R.C.valuation(Z,r) else 0
                                u=ext//(E*topup*prod(p[3] for p in parts if p[0]!=Z)) if topup else 0
                            else:u=budget//W
                            # If q divides the actual row, its positive cofactor
                            # belongs to -sigma(r^e) mod M as well.
                            cap=max(cap,min(upper,u,sig//((-sig)%M or M)))
        caps.append(cap)
    upper=max(named,*caps)
    z=min(b,(upper+1)//(2*M));z-=z%2==0
    while z>=a and gcd(z,prod(ts))>1:z-=2
    return (a,z) if a<=z else None, [named,*caps], [enumerated,loose,closed_order]


def run(rough,limit):
    d=price_data(rough); prior=json.loads((P/'Anchor22X12Receipt.json').read_bytes())
    z={tuple(ix):(int(a),int(b)) for ix,a,b in prior['windows'] if ix not in prior['finite_exterior_excluded']}
    assert len(z)==150
    out=[]; stats=[0]*3; placements=[0]*4
    for ix,w in z.items():
        v,cap,cnt=feasible_emitters(ix,w,d,limit)
        stats=[a+b for a,b in zip(stats,cnt)]
        q0=2*prod(t**j for t,j in zip(V.TARGETS,ix))*w[0]-1
        placements=[a+(c>=q0) for a,c in zip(placements,cap)]
        if v:out.append([list(ix),*map(str,v)])
    return dict(rough=rough,limit=limit,prior=len(z),remaining=len(out),placements=placements,counts=stats,
                shrunk=sum(z[tuple(ix)]!=(int(a),int(b)) for ix,a,b in out),
                excluded=[list(k) for k in sorted(z.keys()-{tuple(ix) for ix,a,b in out})],windows=out)

if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--rough',type=int,default=1_000_001);p.add_argument('--limit',type=int,default=128);p.add_argument('--check',action='store_true');p.add_argument('--cold-input',action='store_true');a=p.parse_args()
    if a.cold_input:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(P/'Anchor22.py'),'--height','12','--check'], check=True, stdout=subprocess.DEVNULL)
    assert 3<=a.rough<=10_000_001 and 0<=a.limit<=2048
    z=run(a.rough,a.limit)
    if a.check:assert z==json.loads((P/'Anchor22X12EmitterTightReceipt.json').read_bytes())
    print(json.dumps(z))
