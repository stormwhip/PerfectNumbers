"""Replay the last exact owner branches in the x8 fixed-Euler sextic."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8SquareAxis import F,price,cert

Q=13166500689523
H={2:(3,10939,1161366379,4548546156871),4:(11,992238491,292556871511),6:(71,39607,188434073647),
   8:(3,3,19,1279,10939,1161366379),10:(23,947)}


def branch(k):
    sc,B,st,a,n=F.branch(6,2);p=F.NEXT[2];_,st,a=next(v for v in F.split(B,st,a,p) if v[0]==2)
    f=F.OUT[p][2];assert F.sigma(p,2)==prod(f) and all(cert(r) for r in f)
    _,st,c=next(v for v in F.split(B,st,a,Q) if v[0]==k)
    f2=H[k];assert F.sigma(Q,k)%prod(f2)==0 and all(cert(r) for r in f2)
    n|=set(f)|set(f2)
    return sc+[p,2,Q,k],B,st,c,n


def run():
    out=[]
    for k in H:
        sc,B,st,c,n=branch(k);z=price(B,st,c,n);out.append(dict(scope=sc,proof=z));print(k,z,flush=True,file=sys.stderr)
    return dict(scope=out[0]['scope'][:-2],owner=Q,results=out,open=[z['scope'][-1] for z in out if not z['proof']['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8SexticTailReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
