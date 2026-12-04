"""Independent checks of exact v3739 branches under f2, v40214467387=28."""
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
small=runpy.run_path(str(H.parents[2]/'Small/Replay.py'))
U,Z=40214467387,3739


@cache
def prefix():
    _,D,_=axis(*base())[2]
    assert prime64(U) and D%U==0 and U%4==3
    rows=[(P,18),(Q,18),(S,2),(U,28)]
    assert prime64(Z) and C.State(rows).D%Z==0 and Z%4==3
    return rows


def domain():
    rows=prefix(); s=C.State(rows); c=C.valuation(s.D,Z)
    j=c+c%2; live=[]
    while s.base//Z**c*Z**j<=B:
        x=C.State(rows+[(Z,j)])
        if not x.conflict and x.base<=B and x.S<=2*x.X:live.append(j)
        j+=2
    assert live==list(range(2,132,2)) and j==264
    return live,j


def replay_leaf(j,raw):
    assert __debug__
    d=json.loads(gzip.decompress(raw))
    assert set(d)=={'j','roots','edges','ec','pock','head','bad','sat'} and d['j']==j
    assert type(j) is int and j%2==0 and 2<=j<=130 and not d['ec'].keys()&d['pock'].keys()
    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64:return prime64(n)
        k=str(n)
        if k in d['ec']:return certify_ecpp(n,d['ec'][k])
        s=set();D=1
        for p,a,w in d['pock'][k]:
            assert 1<p<n and p not in s and 1<=a<=n.bit_length() and 1<w<n
            assert prime(p) and pow(w,n-1,n)==1 and gcd(pow(w,(n-1)//p,n)-1,n)==1
            s.add(p);D*=p**a
        assert (n-1)%D==0 and D*D>n
        return True
    rows=prefix()+[(Z,j)];k,o,head,bad,sat=(d[a] for a in ('roots','edges','head','bad','sat'))
    X=prod(p**a for p,a in rows); sig=prod(sigma(p,a) for p,a in rows)
    D=sig//gcd(X,sig);s=C.State(rows,absent=bad)
    assert not s.conflict and not s.fixed_euler and s.X==X and s.S==sig and s.D==D
    assert all(prime(p) and D%p==0 for p in k)
    assert len(set(bad))==len(bad) and all(p not in {*k,*s.rows} and prime(p) for p in bad)
    a=Fraction(sig,X)*prod(Fraction(sigma(p,e),p**e) for p in k if (e:=small['minexp'](p,C.valuation(D,p),False)))
    assert all(a*Fraction(sigma(p,e),p**e)>2 for p in bad if (e:=small['minexp'](p,1,False)))
    C.validate_forest(s,k,o,head,prime)
    assert len(set(sat))==len(sat) and all(p in s.rows and C.valuation(sig,p)==s.rows[p] for p in sat)
    s.bad=(*s.bad,*sat)
    v=C.Forest(s,k,o,head).lower()[0]
    assert v>B and exhaustive(s,k,o)>B
    return {'f':2,'v40214467387':28,'v3739':j,'floor_log10':len(str(v))-1,'status':'PROVED'}


def replay(requested=()):
    live,tail=domain(); have=set()
    for p in sorted(H.glob('F2-28-3739-*.json.gz')):
        j=int(p.name.removesuffix('.json.gz').split('-')[-1]); assert j in live and j not in have
        if requested and j not in requested:continue
        print(json.dumps(replay_leaf(j,p.read_bytes())),flush=True)
        have.add(j)
    assert set(requested)<=have
    return {'f':2,'v40214467387':28,'axis':Z,'strict_raw_tail':tail,'closed_v3739':sorted(have),
            'remaining_v3739':sorted(set(live)-have),'whole_v40214467387_cell_closed':have==set(live)}


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('j',nargs='*',type=int)
    print(json.dumps(replay(a.parse_args().j)),flush=True)
