"""Certified FAR exponent axis, fully closes the x4 (2,8) deep pair."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4DeepPaid import A,G,AXES,HINTS,FAR,split,cert,small_rows
from GroupedFast import lower
import X8SquareAxis as X

H1=(2,3,3,19,23,29,43,17921,24149309,5696313839,205686446327718893662472071)
H2=(2029,11172785929)
H5=H1+H2+(3,13,37,23899,4485854449)


def run(f):
    e=2;sc,B,st,c,b,ban=G.branch(e,f);p=AXES[e,f];s,a=G.advance(B,st,c,p,4);h=HINTS[p][4]+(FAR,)
    assert G.sigma(p,4)==prod(h) and all(cert(q) for q in h)
    assert G.sigma(FAR,1)==prod(H1)
    F=X.F;old=(F.small_rows,F.certify,X.lower,G.branch,G.small_rows,G.cert,A.split);out=[]
    F.small_rows,F.certify,X.lower,G.small_rows,G.cert,A.split=small_rows,cert,lambda T,r,t,h:lower(T,r,t,h,B),small_rows,cert,split
    try:
        for k,x,y in split(B,s,a,FAR):
            qsc=sc+[p,4,FAR,k]
            if k%2:
                assert k in (1,5) and x.euler
                g=H1 if k==1 else H5;assert G.sigma(FAR,k)%prod(g)==0 and all(cert(r) for r in g)
                z=X.price(B,x,y,b|set(h+g))
            else:
                assert k in (2,6) and not x.euler
                g=tuple(r for r in G.T.O.primes(20000) if r>2 and G.sigma(FAR,k)%r==0)
                if k==2:g=tuple(sorted(set(g)|set(H2)))
                assert G.sigma(FAR,k)%prod(g)==0 and all(cert(r) for r in g)
                G.branch=lambda *_:(qsc,B,x,y,b|set(h+g),ban);z=G.run(e,f)
            out.append(dict(z,scope=qsc,height=k));print(f,k,z,flush=True,file=sys.stderr)
    finally:F.small_rows,F.certify,X.lower,G.branch,G.small_rows,G.cert,A.split=old
    assert [r['height'] for r in out]==[1,2,5,6]
    return dict(scope=sc+[p,4],owner=FAR,live=[1,2,5,6],open=[r['height'] for r in out if not r['closed']],results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pair_hi',choices=(6,8),type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.pair_hi)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4Far{a.pair_hi}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
