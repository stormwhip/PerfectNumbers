"""Exhaust the second certified compulsory owner in the two FAR residuals."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4FarPacket import A,G,X,AXES,HINTS,FAR,H2,split,cert,small_rows,lower
from SquareFarExtension import run as parent

OWNER=1899740815646171396461
H=(3,1396819,639307,1901901733,708320456861428949449)


def run(f):
    base=parent(False);i=next(r for r in base['residual_scopes'] if r['pair']==[2,f]);sc,B,s,a,b,ban=G.branch(2,f)
    p=AXES[2,f];s,a=G.advance(B,s,a,p,4);sc+=[p,4];h=(9328282681,)
    if f==6:
        h=HINTS[p][4]+(FAR,);assert G.sigma(p,4)==prod(h)
        s,a=next((x,y) for k,x,y in split(B,s,a,FAR) if k==2);sc+=[FAR,2];h+=H2
    assert sc==i['scope'] and G.sigma(OWNER,2)==prod(H) and all(cert(q) for q in H+h)
    F=X.F;old=(F.small_rows,F.certify,X.lower,G.branch,G.small_rows,G.cert,A.split)
    F.small_rows,F.certify,X.lower,G.small_rows,G.cert,A.split=small_rows,cert,lambda T,r,t,h:lower(T,r,t,h,B),small_rows,cert,split;out=[]
    try:
        for k,x,y in split(B,s,a,OWNER):
            tsc=sc+[OWNER,k];bad=[q for q in sorted(ban) if y.sigma%q==0]
            if bad:z=dict(closed=True,banned_output=bad)
            else:
                g=H if k==2 else tuple(q for q in G.T.O.primes(20000) if q>2 and G.sigma(OWNER,k)%q==0)
                assert G.sigma(OWNER,k)%prod(g)==0 and all(cert(q) for q in g)
                bb=b|set(h+g);G.branch=lambda *_:(tsc,B,x,y,bb,ban)
                z=X.price(B,x,y,bb) if k%2 else G.run(2,f)
            out.append(dict(z,scope=tsc,height=k));print(f,k,z,flush=True,file=sys.stderr)
    finally:F.small_rows,F.certify,X.lower,G.branch,G.small_rows,G.cert,A.split=old
    assert [r['height'] for r in out]==([1,2,5,6,8,10,12,13] if f==6 else [1,2,5,6,8,10,12,13,16,17,18,20])
    o=[r['height'] for r in out if not r['closed']];assert o==([] if f==6 else [2,6])
    return dict(scope=sc,owner=OWNER,results=out,open=o,closed=not o,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pair_hi',type=int,choices=(2,6));p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.pair_hi)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4SquareSecondOwner{a.pair_hi}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
