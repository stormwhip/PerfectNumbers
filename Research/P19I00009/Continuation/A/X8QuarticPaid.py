"""Strict exact paid exclusions in the final primary-x8 quartic grid."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8QuarticTail import H,branch,split,P,Q,run as tail
import X4GridPrice as G
from PriceMitm import small_rows


def run(selected):
    z=tail();sc,B,st,c,b,ban=branch();assert z['scope']==sc
    if not selected:selected=[tuple(p) for p in z['open']]
    assert len(set(selected))==len(selected) and all(list(p) in z['open'] for p in selected)
    def br(e,f):
        _,s,a=next(v for v in split(B,st,c,P) if v[0]==e);_,s,a=next(v for v in split(B,s,a,Q) if v[0]==f)
        g=H[P].get(e,());h=H[Q][f]
        assert G.sigma(P,e)%prod(g)==0 and G.sigma(Q,f)%prod(h)==0 and all(G.cert(q) for q in g+h)
        return sc+[P,e,Q,f],B,s,a,b|set(g+h),ban
    old,sm=G.branch,G.small_rows;G.branch,G.small_rows=br,small_rows;out=[]
    try:
        for p in selected:
            v=G.run(*p);out.append(dict(pair=list(p),**v));print(p,v,flush=True,file=sys.stderr)
    finally:G.branch,G.small_rows=old,sm
    a={tuple(v['pair']) for v in out if v['closed']}
    return dict(scope=sc,axes=[P,Q],live=z['open'],results=out,open=[h for h in z['open'] if tuple(h) not in a],new_original_exclusions=[])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pairs',nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    pairs=[tuple(map(int,p.split('x'))) for p in a.pairs];z=run(pairs)
    if a.check:assert not pairs and z==json.loads(Path(__file__).with_name('X8QuarticPaidReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
