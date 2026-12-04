"""Cold replay of f22/e4/h2 on the forced pivot 76544487960776461."""
from fractions import Fraction
from functools import cache
from math import gcd,prod
from pathlib import Path
import argparse,gzip,json,runpy,sys

H=Path(__file__).resolve().parent
R=H.parents[3]
sys.path[:0]=[str(H.parent),str(R/'Nov25/Compose'),str(R/'P7I00007/H2Next')]
from Replay import B,P,Q,S,sigma,base,axis,prime64,certify_ecpp
import Compose as C
from Exhaustive import replay as exhaustive
fixed=runpy.run_path(str(H.parents[2]/'Small/Replay.py'))['independent_forest']
F,E,J=22,4,2
U,V,Z=28843,1725966669365401,76544487960776461
EXPECTED=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32]


@cache
def prefix():
    _,D0,_=axis(*base())[F]
    rows=[(P,18),(Q,18),(S,F)]
    assert U not in dict(rows) and prime64(U) and D0%U==0
    rows.append((U,E))
    assert V not in dict(rows) and prime64(V) and C.State(rows).D%V==0
    rows.append((V,J))
    assert Z not in dict(rows) and prime64(Z) and C.State(rows).D%Z==0
    return tuple(rows)


def domain():
    rows=prefix(); d=C.State(rows); c=C.valuation(d.D,Z); k=c;live=[]
    while d.base//Z**c*Z**k<=B:
        if k%2==0 or k%4==Z%4==1:
            s=C.State(rows+((Z,k),))
            if not s.conflict and s.base<=B and (1+k%2)*s.S<=2*s.X:live.append(k)
        k+=1
    assert live==EXPECTED and k==66
    return live,k


def verify(k,raw):
    assert __debug__ and type(k) is int and k in EXPECTED
    d=json.loads(gzip.decompress(raw))
    assert set(d)=={'k','roots','edges','bad','head','ec','pock'} and d['k']==k
    assert not d['ec'].keys() & d['pock'].keys()
    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64:return prime64(n)
        text=str(n)
        if text in d['ec']:return certify_ecpp(n,d['ec'][text])
        seen=set();a=1
        for p,e,x in d['pock'][text]:
            assert 1<p<n and p not in seen and 1<=e<=n.bit_length() and 1<x<n
            assert prime(p) and pow(x,n-1,n)==1 and gcd(pow(x,(n-1)//p,n)-1,n)==1
            seen.add(p);a*=p**e
        assert (n-1)%a==0 and a*a>n
        return True
    rows=prefix()+((Z,k),);r,o,b,head=(d[x] for x in ('roots','edges','bad','head'))
    x=prod(p**e for p,e in rows); rawsig=prod(sigma(p,e) for p,e in rows)
    assert rawsig&-rawsig==1+k%2
    odd=rawsig//(1+k%2);resid=odd//gcd(x,odd)
    s=C.State(rows,absent=b)
    assert not s.conflict and s.X==x and s.D==resid and s.fixed_euler==bool(k%2)
    def least(p,e):
        j=e+e%2
        return min(j,e+(1-e)%4) if not s.fixed_euler and p%4==1 else j
    assert len(r)==len(set(r)) and all(prime(p) and resid%p==0 for p in r)
    assert len(b)==len(set(b)) and all(p not in {2,*r,*dict(rows)} and prime(p) for p in b)
    abb=Fraction(rawsig,x)*prod(Fraction(sigma(p,e),p**e) for p in r if (e:=least(p,C.valuation(resid,p))))
    assert all(abb*Fraction(sigma(p,e),p**e)>2 for p in b if (e:=least(p,1)))
    C.validate_forest(s,r,o,head,prime)
    a=C.Forest(s,r,o,head).lower()[0];b=fixed(s,r,o) if k%2 else exhaustive(s,r,o)
    assert a>B and b>B
    return {'f':F,'e':E,'h':J,'pivot':Z,'k':k,'floor_log10':len(str(a))-1,'status':'PROVED'}


def replay(only=()):
    live,tail=domain();closed=[]
    for k in live:
        p=H/f'F22E4H2K{k}.json.gz'
        if (not only or k in only) and p.is_file():
            print(json.dumps(verify(k,p.read_bytes())),flush=True)
            closed.append(k)
    assert set(only)<=set(closed)
    return {'f':F,'e':E,'h':J,'pivot':Z,'strict_raw_tail':tail,'live':live,'closed':closed,
            'open':sorted(set(live)-set(closed)),'complete_h2':closed==live}


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('k',type=int,nargs='*')
    print(json.dumps(replay(a.parse_args().k)),flush=True)
