"""Recompute h48 square's paid upper secondary carriers and verify every rectangle."""
from argparse import ArgumentParser
from pathlib import Path
import gzip,json,sys
from math import gcd
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H48Nested as A
from H60Lattice import certify

EXTRA={24:(31,41,32251,954221,101,151,166151,237701),28:(6323,),30:()}
ADAPT={24:(84,254),28:(98,318)}


def regen(e):
    assert __debug__ and e in EXTRA
    _,q,ax=A.initial(2); assert e in ax and q==40043070799
    old=A.carrier; previous=A.K.get((2,e)); windows=[]; ex=EXTRA[e]
    assert all(A.O.owner_registry()(x) and A.R.C.sigma(q,e)%x==0 for x in ex)
    def wrap(data,i,col,**kw):
        z=old(data,i,col,**kw);assert z['complete']
        if z['open']:
            s,d,F=data['blocks'][i];assert d==13 and s==data['ts'][0]
            got=[]
            for ids,b in sorted(col.items()):
                t=old(data,i,{ids:b},**kw);assert t['complete'] and len(t['remaining'])==t['open'];got.extend(t['remaining'])
            assert len(got)==z['open'] and got[:20]==z['remaining']
            windows.extend([u,list(ids),lo%m,lo,hi,F,m,lo,hi,cl,ch,(hi-lo)//m+1,(ch-cl)//m+1] for ids,u,lo,hi,cl,ch,m in got)
        return z
    A.K[2,e]=(*(previous or ()),*ex);A.carrier=wrap
    try:z=A.run(2,e,'primary')
    finally:
        A.carrier=old
        if previous is None:del A.K[2,e]
        else:A.K[2,e]=previous
    assert z['scope']==[12,48,A.P,2,q,e] and not (z['named'] or z['interior'] or z['free'])
    assert not z['closed'] and len(windows)==(54 if e==30 else ADAPT[e][0])
    return z,windows


def adaptive(e,wide):
    from H60Lattice import digest
    sys.path.append(str(HERE.parent/'D'))
    from SmallDivisorPoly import divided_poly_certificate
    x=json.loads(gzip.decompress((HERE/f'H48Square{e}Adaptive.json.gz').read_bytes()))
    boxes,bands=ADAPT[e]
    assert x['sha']==digest(wide) and len(x['classes'])==len(wide)==boxes
    count=roots=0
    for w,(side,ts) in zip(wide,x['classes'],strict=True):
        e,_,r,lo,hi,Z,M,L,U,C,V,N,K=w
        assert e==2 and gcd(Z,M)==gcd(r,M)==1 and L%M==U%M==r and C%M==V%M==Z*pow(r,-1,M)%M
        assert 0<lo<=L<=U<=hi and 0<C<=V and N==1+(U-L)//M and K==1+(V-C)//M
        assert side in (0,1) and 1<=len(ts)<=2048
        g,h=((L,U),(C,V))[side]
        for X,poly in ts:
            assert type(X) is int and 0<=X<=(h-g)//M
            if X:
                power,f=poly;rr=divided_poly_certificate(f,power,Z,g,M,X)
            else:
                assert poly is None;rr=[0]
            roots+=len(rr);assert all(Z%(g+M*y) for y in rr)
            g+=(X+1)*M;count+=1
        assert g==h+M
    assert count==bands and roots==0
    return dict(wide_classes=len(wide),wide_sha256=x['sha'],checked=dict(polynomials=count,root_candidates=roots),remaining=[])


def check(e):
    z,w=regen(e)
    t=adaptive(e,w) if e in ADAPT else certify(w,json.loads((HERE/'H48Square30Polys.json').read_bytes()))
    assert not t['remaining']
    return dict(scope=z['scope'],proof=z,quadratic=t,closed=True)


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('e',type=int,choices=sorted(EXTRA));g=a.add_mutually_exclusive_group(required=True)
    g.add_argument('--check',action='store_true');g.add_argument('--windows',action='store_true');p=a.parse_args()
    print(json.dumps(regen(p.e)[1] if p.windows else check(p.e),sort_keys=True),flush=True)
