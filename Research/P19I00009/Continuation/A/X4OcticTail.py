"""Exact paid upper endpoints in the x4 primary octic grid."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X4GridPrice as G
from X4OcticGrid import branch,run as grid
from PriceMitm import small_rows


def state(e,f):
    sc,B,st,c,b,ban=branch();s,a=G.advance(B,st,c,G.P,e);s,a=G.advance(B,s,a,G.Q,f)
    for p,k in ((G.P,e),(G.Q,f)):
        h=G.H[p].get(k,());assert G.sigma(p,k)%G.prod(h)==0 and all(G.cert(q) for q in h);b|=set(h)
    return sc+[G.P,e,G.Q,f],B,s,a,b,ban


def run():
    base=grid();live=base['open'];out=[]
    old,sm=G.branch,G.small_rows;G.branch,G.small_rows=state,small_rows
    try:
        for e,f in live:
            v=G.run(e,f);assert v['scope']==base['scope']+[G.P,e,G.Q,f]
            out.append(v);print(e,f,v,flush=True,file=sys.stderr)
    finally:G.branch,G.small_rows=old,sm
    return dict(scope=base['scope'],axes=base['axes'],live=live,result=out,open=[h for h,v in zip(live,out) if not v['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4OcticTailReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
