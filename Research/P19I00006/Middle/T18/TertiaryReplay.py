"""Exact tertiary domains and cold-checked finite forest subsets at t=18."""
from functools import cache
from math import gcd, prod
from fractions import Fraction
from pathlib import Path
import argparse,gzip,json,runpy,sys

H=Path(__file__).resolve().parent
R=H.parents[2]
sys.path[:0]=[str(H),str(R/'Nov25/Compose'),str(R/'P7I00007/H2Next')]
from Replay import B,Q,P,S,sigma,base,axis,prime64,certify_ecpp
import Compose as C
from Exhaustive import replay as exhaustive

AXES={
    10: (955144268840958380555523412852166018719676227099087415065969996808437926007869738945709,
         [1,2,4,5,6,8],17),
    24: (217129446082437846693443687448458501,[1,2,4,5,6,8,9,10,12,13,14,16],34),
    42: (937381704425261181562002546529,[1,2,4,5,6,8,9,10,12,13,14],29),
    58: (3251862577704370802925211,[2,4,6,8,10],23),
}


def valuation(v,p):
    a=0
    while v%p==0:
        a+=1;v//=p
    return a


def scopes(f,X,D,raw_sigma,prime):
    r,live,tail=AXES[f]
    assert f%2==0 and r not in {P,Q,S} and prime(r)
    c=valuation(D,r)
    assert c>0 and gcd(X,D)==1
    out={}
    h=c
    while X*(D//r**c)*r**h<=B:
        if h%2==0 or h%4==r%4==1:
            x=X*r**h
            s=raw_sigma*sigma(r,h)
            assert (s&-s)==1+h%2
            odd=s//(1+h%2)
            d=odd//gcd(odd,x)
            if gcd(d,x)==1 and x*d<=B and s<=2*x:
                out[h]=(x,d,s)
        h+=1
    assert list(out)==live and h==tail
    return out


def minimum(z,c,euler_fixed):
    ordinary=c+c%2
    if euler_fixed or z%4!=1:return ordinary
    return min(ordinary,c+(1-c)%4)


def verify(f,d,xyz):
    assert set(d)=={'f','axis','ec','pock','forests'} and d['f']==f and d['axis']==AXES[f][0]
    assert not d['ec'].keys() & d['pock'].keys()
    @cache
    def prime(z):
        assert z>=2
        if z<2**64:return prime64(z)
        key=str(z)
        if key in d['ec']:return certify_ecpp(z,d['ec'][key])
        factors=d['pock'][key]
        k=1;seen=set()
        for p,e,a in factors:
            assert 1<p<z and p not in seen and 1<=e<=z.bit_length() and 1<a<z
            assert prime(p) and pow(a,z-1,z)==1 and gcd(pow(a,(z-1)//p,z)-1,z)==1
            seen.add(p);k*=p**e
        assert (z-1)%k==0 and k*k>z
        return True
    allrows=scopes(f,*xyz,prime)
    assert d['forests'].keys()<={str(e) for e in allrows}
    fixed=runpy.run_path(str(H.parents[1]/'Small/Replay.py'))['independent_forest']
    floors={}
    for e in sorted(map(int,d['forests'])):
        X,D,U=allrows[e]
        r=d['axis']; rows=[(P,18),(Q,18),(S,f),(r,e)]
        k,edges,bad,head=d['forests'][str(e)]
        assert len(set(bad))==len(bad) and all(p not in {2,P,Q,S,r,*k} and prime(p) for p in bad)
        assert all(prime(p) and D%p==0 for p in k)
        A=Fraction(U,X)*prod(Fraction(sigma(p,g),p**g) for p in k
                if (g:=minimum(p,valuation(D,p),bool(e%2))))
        assert all(A*Fraction(sigma(p,g),p**g)>2 for p in bad if (g:=minimum(p,1,bool(e%2))))
        s=C.State(rows,absent=bad)
        assert not s.conflict and s.X==X and s.D==D
        C.validate_forest(s,k,edges,head,prime)
        lo=C.Forest(s,k,edges,head).lower()[0]
        assert lo>B and (fixed(s,k,edges) if e%2 else exhaustive(s,k,edges))>B,(f,e)
        floor=len(str(lo))-1;floors[e]=floor
        print(json.dumps({'f':f,'tertiary_exponent':e,'strict_floor_log10':floor}),flush=True)
    from NestedReplay import PIVOTS, verify as verify_nested
    covered=set(floors)
    for e in sorted(set(allrows)-covered):
        p=H/f'Nested{f}-{e}.json.gz'
        if (f,e) in PIVOTS and p.exists():
            nested=verify_nested(f,e,json.loads(gzip.decompress(p.read_bytes())),xyz)
            print(json.dumps(nested),flush=True)
            if nested['complete']:covered.add(e)
    return {'f':f,'axis':d['axis'],'arithmetic_live':list(allrows),'closed':sorted(covered),
            'open':sorted(set(allrows)-covered),'whole_satellite_fiber_closed':covered==set(allrows)}


def main():
    assert __debug__
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('f',type=int,nargs='*')
    requested=ap.parse_args().f
    A,C=base(); data=axis(A,C)
    found={f for f in AXES if (H/f'Tertiary{f}.json.gz').exists()}
    assert set(requested)<=found
    for f in requested or sorted(found):
        packet=gzip.decompress((H/f'Tertiary{f}.json.gz').read_bytes())
        result=verify(f,json.loads(packet),data[f])
        print(json.dumps(result),flush=True)

if __name__=='__main__':main()
