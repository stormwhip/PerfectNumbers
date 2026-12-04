"""Nested exact fourth-axis forests for the last hard f=10 and f=42 cells."""
from functools import cache
from math import gcd,prod
from pathlib import Path
from fractions import Fraction
import argparse,gzip,json,runpy,sys

H=Path(__file__).resolve().parent
R=H.parents[2]
sys.path[:0]=[str(H),str(R/'Nov25/Compose'),str(R/'P7I00007/H2Next')]
from Replay import B,P,Q,S,sigma,base,axis,prime64,certify_ecpp
from TertiaryReplay import AXES,scopes,minimum,valuation
import Compose as C
from Exhaustive import replay as exhaustive

PIVOTS={(10,1):1313320391039742163940254413904376474252959,
        (42,6):169901801777}


def verify(f,e,d,xyz):
    r=AXES[f][0];z=PIVOTS[f,e]; prefix=[(P,18),(Q,18),(S,f),(r,e)]
    assert set(d)=={'f','e','r','z','ec','pock','forests','over'}
    assert (d['f'],d['e'],d['r'],d['z'])==(f,e,r,z)
    assert not d['ec'].keys() & d['pock'].keys()
    @cache
    def prime(n):
        if n<2**64:return prime64(n)
        k=str(n)
        if k in d['ec']: return certify_ecpp(n,d['ec'][k])
        ps=set();K=1
        for p,a,w in d['pock'][k]:
            assert 1<p<n and p not in ps and 1<=a<=n.bit_length() and 1<w<n
            assert prime(p) and pow(w,n-1,n)==1 and gcd(pow(w,(n-1)//p,n)-1,n)==1
            ps.add(p);K*=p**a
        assert (n-1)%K==0 and K*K>n
        return True
    X,D,U=scopes(f,*xyz,prime)[e]
    assert z not in {P,Q,S,r} and prime(z) and D%z==0
    c=valuation(D,z);j=c; live={}
    while X*(D//z**c)*z**j<=B:
        if j%2==0 or e%2==0 and j%4==z%4==1:
            x=X*z**j;s=U*sigma(z,j)
            assert (s&-s)==1+(e%2 or j%2)
            odd=s//(s&-s);v=odd//gcd(odd,x)
            if gcd(v,x)==1 and v*x<=B and s<=2*x:live[j]=(x,v,s)
        j+=1
    expect={(10,1):([2,4,6,8,10,12,14],32),(42,6):([1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22],45)}
    assert (list(live),j)==expect[f,e]
    assert d['forests'].keys().isdisjoint(d['over']) and (d['forests'].keys()|d['over'].keys())<={str(j) for j in live}
    fixed=runpy.run_path(str(H.parents[1]/'Small/Replay.py'))['independent_forest']
    closed=set()
    for j in sorted(map(int,d['forests'].keys()|d['over'].keys())):
        p=list(prefix)+[(z,j)]; x,v,sigma_product=live[j]; occupied=bool(e%2 or j%2)
        def abund(k):
            assert len(k)==len(set(k)) and all(prime(a) and v%a==0 for a in k)
            return Fraction(sigma_product,x)*prod(Fraction(sigma(a,b),a**b) for a in k
                   if (b:=minimum(a,valuation(v,a),occupied)))
        key=str(j)
        if key in d['over']:
            assert abund(d['over'][key])>2
            why='abundancy'
        else:
            roots,edges,bans,head=d['forests'][key]; lower=abund(roots)
            assert all(a not in [2,*roots,*(b for b,c in p)] and prime(a) for a in bans)
            assert len(bans)==len(set(bans))
            assert all(lower*Fraction(sigma(a,b),a**b)>2 for a in bans if (b:=minimum(a,1,occupied)))
            s=C.State(p,absent=bans);assert not s.conflict and s.X==x and s.D==v
            C.validate_forest(s,roots,edges,head,prime)
            lo=C.Forest(s,roots,edges,head).lower()[0]
            assert lo>B and (fixed(s,roots,edges) if occupied else exhaustive(s,roots,edges))>B,(f,e,j)
            why=len(str(lo))-1
        closed.add(j)
        print(json.dumps({'f':f,'e':e,'nested_exponent':j,'strict':why}),flush=True)
    return {'f':f,'e':e,'pivot':z,'domain':list(live),'closed':sorted(closed),
            'open':sorted(live.keys()-closed),'complete':closed==live.keys()}


def main():
    assert __debug__
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('f',type=int,nargs='*'); args=ap.parse_args()
    A,C=base();data=axis(A,C)
    for f,e in PIVOTS:
        if args.f and f not in args.f:continue
        p=H/f'Nested{f}-{e}.json.gz'
        if p.exists():print(json.dumps(verify(f,e,json.loads(gzip.decompress(p.read_bytes())),data[f])),flush=True)

if __name__=='__main__':main()
