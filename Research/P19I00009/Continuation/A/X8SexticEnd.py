"""Disjoint fixed-Euler return prices in the x8 primary sextic continuation."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8SquareAxis import F,price,cert


def run():
    sc,B,st,a,bank=F.branch(6,2);p=F.NEXT[2];out=[]
    for k in (8,10):
        _,ch,c=next(v for v in F.split(B,st,a,p) if v[0]==k)
        f=F.OUT[p].get(k,());assert F.sigma(p,k)%prod(f)==0 and all(cert(q) for q in f)
        z=price(B,ch,c,bank|set(f));assert z['closed']
        out.append(dict(scope=sc+[p,k],proof=z))
    return dict(scope=sc,exclusions=out,new_original_exclusions=[])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8SexticEndReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
