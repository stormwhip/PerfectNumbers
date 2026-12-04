"""Cold, network-free exclusion of exactly the f12/h64 cell."""
from functools import cache
from itertools import product
import json
from math import gcd,lcm,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'B'))
from Domain import BASE,E,O,R,heights,registry,seed
from Emitter78 import parity_floor
from Linear import crt,divisors,part
from ManyTargets import cost

B,T,S=R.B,R.T,R.SECOND[12]
V=R.C.valuation
L=323382274313407144048000796065811867181823
M=126580744002195484920010253865802472930756403124679257597635949153747
A=141981857087820759830677853571917
F5=(41,661,10547564603406781)
F13=(13,937,3084173,1922507159,L)
F65=(131,5591,11311)
FL2=(3,367,2161,347234359,M)
HINTS={*BASE,*F5,*F13,*F65,*FL2}


def authenticate():
    reg=registry((HERE/'Primes.json',))
    def pock(n, factors):
        f=prod(factors)
        assert len(set(factors))==len(factors) and f*f>n and (n-1)%f==0
        assert pow(2,n-1,n)==1 and all(gcd(pow(2,(n-1)//q,n)-1,n)==1 for q in factors)
    fs=(754249,20225987,293128793)
    assert all(reg(q) for q in fs)
    pock(A,fs);pock(L,(A,))
    @cache
    def prime(p):return p==L or reg(p)
    assert all(prime(p) for p in HINTS)
    assert prod(F5)==part(S,5) and prod(F13)==part(S,13) and part(S,65)%prod(F65)==0
    assert prod(FL2)==R.C.sigma(L,2)
    O.owner_registry=lambda:prime


def exact_split(rows, p, want):
    X,_,D=E.state(rows); c=V(D,p)
    assert O.owner_registry()(p) and c==1
    baseline=X*(D//p**c)
    tail=c
    while baseline*p**tail<=B:tail+=1
    assert baseline*p**(tail-1)<=B<baseline*p**tail
    got=E.split(rows,p)
    assert got==want==[e for e in range(c,tail) if E.state({**rows,p:e}) is not None]
    return dict(owner=p,spectrum=got,first_unaffordable=tail)


def check_leaf(rows, targets):
    X,out,D=E.state(rows)
    assert not any(e%2 for e in rows.values())
    own=tuple(sorted(p for p in HINTS|set(O.primes(3000)) if D%p==0))
    assert all(O.owner_registry()(p) for p in own)
    options={}
    for p in own:
        c=V(D,p)
        # An unpaid valuation c has already been reserved by D; only the
        # extra height enters this affordability filter.
        bounds=[];e=c
        while X*D*p**(e-c)<=B:
            if e%2==0 or p%4==e%4==1:
                sig=R.C.sigma(p,e)
                if all(V(out,t)+V(sig,t)<=u for t,u in rows.items()):bounds.append(e)
            e+=1
        if not bounds:
            return dict(closed=True,reason='no_role',owner=p,first_unaffordable=e)
        options[p]=tuple(e-c for e in bounds if e%2==0)
    assert all(options.values())
    raw,worst,ordinary,_,gaps=cost(rows,targets,own,details=True)
    assert set(ordinary)==set(own) and raw>B*worst and all(g>0 for g in gaps)
    D0=D//prod(p**V(D,p) for p in own)
    blocks=tuple((d,z) for p,e in rows.items() for d in divisors(e+1)[1:]
                 if (z:=gcd(part(p,d),D0))>1)
    assert prod(z for _,z in blocks)==D0
    assert all(gcd(z,w)==1 for j,(_,z) in enumerate(blocks) for _,w in blocks[j+1:])
    assert all(gcd(d,z)==1 for d,z in blocks)
    mass=X*D*prod(p**min(es) for p,es in options.items())*prod(parity_floor(z) for _,z in blocks)
    powers=tuple(tuple(p**i for i in range(g+1)) for p,g in zip(targets,gaps))
    n=0
    for factors in product(*powers):
        m=prod(factors);lo=max(5,2*m-1);hi=int(B*m*m/raw)
        if lo>hi:continue
        n+=1
        # Any exterior linear Euler prime is above the *entire* spare mass
        # cap, regardless of who emits it (including any free emitter).
        assert lo>B//mass
        for d,Z in blocks:
            # Nonramified q|Phi_d(p) implies q=1 mod d; Euler q=1 mod 4.
            # The complementary divisor satisfies c=Z mod lcm(4,d) and
            # c=-Z mod m because qc=Z and q=-1 mod m.
            k=lcm(4,d);mod=lcm(k,m)
            qr=crt(-1,m,1,k);cr=crt(-Z,m,Z,k)
            if qr is None or cr is None:continue
            low=lo+(qr-lo)%mod; high=min(hi,Z);high-=(high-qr)%mod
            if low>high:continue
            for _ in range(4):
                a=(Z+high-1)//high;a+=(cr-a)%mod
                b=Z//low;b-=(b-cr)%mod
                if a>b:break
                assert a>0
                u=(Z+b-1)//b;v=Z//a
                low=max(low,u+(qr-u)%mod);high=min(high,v-(v-qr)%mod)
                if low>high:break
            else:
                raise AssertionError(('interior window open',d,m,low,high))
    return dict(closed=True,reason='all_roles',targets=targets,gaps=gaps,owners=len(own),
                nonlinear_named_floor=len(str(int(raw/worst)))-1,linear_coordinates=n,
                interior=0,exterior=0)


def check():
    assert __debug__
    authenticate()
    assert 64 in heights()
    root=seed(64)
    primary=exact_split(root,L,[2,4,6,8,10]);print(json.dumps(primary),flush=True)
    secondary=exact_split({**root,L:2},M,[2,4]);print(json.dumps(secondary),flush=True)
    seen=set()
    for e in primary['spectrum']:
        if e==2:
            jobs=tuple(((e,j),{**root,L:e,M:j},(T,S,M)) for j in secondary['spectrum'])
        else:
            jobs=(((e,),{**root,L:e},(T,S,L)),)
        for path,rows,targets in jobs:
            assert path not in seen
            z=check_leaf(rows,targets);assert z['closed']
            seen.add(path)
            print(json.dumps(dict(path=path,**z)),flush=True)
    assert seen=={(2,2),(2,4),(4,),(6,),(8,),(10,)}
    return dict(f=12,h=64,closed=True,primary=primary,secondary=secondary,covered=sorted(seen))


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'])
    print(json.dumps(check()),flush=True)
