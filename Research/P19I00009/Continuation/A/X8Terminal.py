"""Deeper exact fixed-Euler anchor-2/x8 subpartitions (no original credit)."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8Further import branch,split,sigma,price,NEXT,OUT,certify,Q

AXES={(2,8,2):Q,(6,2,6):4867416396149206578024690611,(6,2,2):13166500689523}


def run(h,e,k):
    scope,B,st,a,bank=branch(h,e);p=NEXT[e]
    _,st,a=next(v for v in split(B,st,a,p) if v[0]==k)
    f=OUT[p][k];assert sigma(p,k)==prod(f) and all(certify(r) for r in f)
    bank|=set(f);q=AXES[h,e,k]
    assert a.d%q==0 and certify(q)
    live=[];out={}
    extra={13166500689523:{2:(3,10939,1161366379,4548546156871),6:(71,39607),8:(3,3,19,1279),10:(23,947)}}
    for j,ch,c in split(B,st,a,q):
        live.append(j);g=extra.get(q,{}).get(j,())
        assert sigma(q,j)%prod(g)==0 and all(certify(r) for r in g)
        out[str(j)]=price(B,ch,c,bank|set(g));print(h,e,k,j,out[str(j)],file=sys.stderr,flush=True)
    return dict(scope=scope+[p,k],owner=q,live=live,results=out,open=[j for j in live if not out[str(j)]['closed']],new_original_exclusions=[])

if __name__=='__main__':
    cl=argparse.ArgumentParser(description=__doc__);cl.add_argument('axis',type=int,nargs=3);cl.add_argument('--check',action='store_true');op=cl.parse_args()
    z=run(*op.axis)
    if op.check:assert z==json.loads(Path(__file__).with_name('X8Terminal'+'x'.join(map(str,op.axis))+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
