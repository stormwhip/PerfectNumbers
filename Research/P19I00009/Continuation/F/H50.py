"""Standalone cold h50 whole-cell check with explicit exterior emitter roles."""
from bisect import bisect_left,bisect_right
from itertools import product
import json
from math import gcd,isqrt,lcm,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/'B')]
from Domain import BASE,E,O,R,heights,registry,seed
from Emitter78 import parity_floor
from Linear import crt,divisors,part
from ManyTargets import cost
from Close64 import exact_split

B,T,S=R.B,R.T,R.SECOND[12]
V=R.C.valuation
L=1424481794728630105583549126585295755595857197522049042671
M=2693336257469374652293371125512185900910138528129298310939102405235899841
F3=(3,7,7,829,138739)
F17=(2687,17259217,101063506459969,L)
FL2=(3,957949,2651989,31004734867,3188304891679706713,M)
HINTS={*BASE,*F3,*F17,*FL2,103}


def setup():
    assert __debug__ and 50 in heights()
    reg=registry((HERE/'H50Primes.json',HERE/'H50NestedPrimes.json'))
    O.owner_registry=lambda:reg
    assert all(reg(p) for p in HINTS)
    assert prod(F3)==part(S,3) and prod(F17)==part(S,17) and part(S,51)%103==0
    assert prod(FL2)==R.C.sigma(L,2)
    return seed(50)


def ceil(a,b):return -(-a//b)


def block_topup(z,d):
    if isqrt(z)**2==z:return 1
    k=2*d;cut=100001
    # Every unramified prime in z is 1 mod 2d; testing composites as well
    # can only lower the chosen endpoint.
    return max(parity_floor(z),next((r for r in range(k+1,cut,k) if V(z,r)%2),1+(cut-1)//k*k))


def interior(blocks,lo,hi,m):
    for d,Z in blocks:
        k=lcm(4,d);mod=lcm(k,m)
        qr=crt(-1,m,1,k);cr=crt(-Z,m,Z,k)
        if qr is None or cr is None:continue
        low=lo+(qr-lo)%mod;high=min(hi,Z);high-=(high-qr)%mod
        if low>high:continue
        for _ in range(4):
            a=ceil(Z,high);a+=(cr-a)%mod
            b=Z//low;b-=(b-cr)%mod
            if a>b:break
            assert a>0
            u=ceil(Z,b);v=Z//a
            low=max(low,u+(qr-u)%mod);high=min(high,v-(v-qr)%mod)
            if low>high:break
        else:raise AssertionError(('interior window',d,m,low,high))


def check_leaf(rows,targets):
    X,out,D=E.state(rows)
    ts=tuple(p for p in targets if V(out,p)<rows[p])
    own=tuple(sorted(p for p in HINTS|set(O.primes(3000)) if D%p==0))
    assert all(O.owner_registry()(p) for p in own)
    raw,worst,ordinary,_,gaps=cost(rows,ts,own,details=True)
    assert set(ordinary)==set(own) and raw>B*worst
    result=dict(closed=True,targets=ts,gaps=gaps,owners=len(own),nonlinear_named_floor=len(str(int(raw/worst)))-1)
    if any(e%2 for e in rows.values()):
        assert worst==1
        return dict(result,reason='fixed_euler')
    assert len(ts)==3 and ts[1]==S
    D0=D//prod(p**V(D,p) for p in own)
    blocks=tuple((d,z) for p,e in rows.items() for d in divisors(e+1)[1:] if (z:=gcd(part(p,d),D0))>1)
    assert prod(z for _,z in blocks)==D0 and all(d%2==1 and gcd(d,z)==1 for d,z in blocks)
    assert all(gcd(z,w)==1 for i,(_,z) in enumerate(blocks) for _,w in blocks[i+1:])
    G=tuple(tuple(p**j for j in range(g+1)) for p,g in zip(ts,gaps))
    options={};mins={}
    for p in own:
        c=V(D,p);li=[]
        for e in range(c+c%2,c+(B//(X*D)).bit_length()+1,2):
            up=p**(e-c)
            if X*D*up>B:break
            sig=R.C.sigma(p,e)
            if any(V(out,t)+V(sig,t)>h for t,h in rows.items()):continue
            ids=tuple(V(sig,t) for t in ts);hh=prod(g[i] for g,i in zip(G,ids))
            li.append((up,sig,ids,p**e,hh*hh))
        assert li
        mins[p]=min(a[0] for a in li);options[p]=li
    topups=tuple(block_topup(z,d) for d,z in blocks)
    mass=X*D*prod(mins.values())*prod(topups)
    freecap=B//mass
    caps=(freecap,*(B//(mass//(z*f)) for (_,z),f in zip(blocks,topups)))
    raw_coordinates=ext_coordinates=prefix_empty=0
    for ids in product(*(range(g+1) for g in gaps)):
        m=prod(g[i] for g,i in zip(G,ids));lo=max(5,2*m-1);hi=int(B*m*m/raw)
        if lo>hi:continue
        raw_coordinates+=1
        interior(blocks,lo,hi,m)
        hi=min(hi,freecap)
        if lo>hi:continue
        ext_coordinates+=1
        # The named ordinary emitter's own price and top-up replace its minimum.
        for p,li in options.items():
            for up,sig,js,w,h2 in li:
                if any(i+j>g for i,j,g in zip(ids,js,gaps)):continue
                cap=min(hi,B//(mass//mins[p]*up),sig//((-sig)%m or m))
                assert lo>cap or raw*lo*w>B*m*m*ordinary[p]*h2,('named exterior',p,ids)
        # Tighten only across provably impossible Euler candidates. At the
        # budget stop, retain the entire unscanned upper interval.
        assert (lo+1)%(2*m)==0 and lo%4==1
        for _ in range(256):
            if lo>hi:break
            if (all((lo+1)%(p**(j+1)) for p,j in zip(ts,ids)) and gcd(lo,X*D)==1 and
                all(lo==p or lo%p for p in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97))):break
            lo+=4*m
        if lo>hi:prefix_empty+=1;continue
        # A free or single-carrier ordinary input W obeys qW<=cap and
        # qH<3W/2. Independently N>raw*2q^2/(3m^2H). Thus H is in a
        # strict lower and strict upper interval, with no emitter scan.
        den=2*lo*lo;hmin=int(raw*den/(3*B*m*m))+1
        hmax=tuple((3*cap-1)//den for cap in caps)
        if hmin>max(hmax):continue
        for i,j in product(range(gaps[0]-ids[0]+1),range(gaps[2]-ids[2]+1)):
            a=G[0][i]*G[2][j];stop=gaps[1]-ids[1]+1
            start=bisect_left(G[1],ceil(hmin,a),0,stop)
            for k,upper in enumerate(hmax):
                assert bisect_right(G[1],upper//a,0,stop)<=start,('anonymous exterior',k,ids,i,j)
    return dict(result,reason='all_roles',indices=[d for d,_ in blocks],linear_coordinates=raw_coordinates,
                exterior_coordinates=ext_coordinates,prefix_empty=prefix_empty,
                unresolved=dict(interior=0,named_exterior=0,free_exterior=0,carrier_exterior=[0]*len(blocks)))


def check():
    root=setup()
    a=exact_split(root,L,[2,4,6,8]);b=exact_split({**root,L:2},M,[1,2,4,5])
    print(json.dumps(a),flush=True);print(json.dumps(b),flush=True)
    covered=[]
    for i in a['spectrum']:
        for j in (b['spectrum'] if i==2 else (None,)):
            path=(i,) if j is None else (i,j)
            rows={**root,L:i};target=L
            if j is not None:rows[M]=j;target=M
            z=check_leaf(rows,(T,S,target));assert z['closed'] and path not in covered
            covered.append(path);print(json.dumps(dict(path=path,**z)),flush=True)
    assert set(covered)=={(2,1),(2,2),(2,4),(2,5),(4,),(6,),(8,)}
    return dict(f=12,h=50,closed=True,primary=a,secondary=b,covered=covered)


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'])
    print(json.dumps(check()),flush=True)
