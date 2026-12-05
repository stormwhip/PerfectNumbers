"""Cold exact paid closures for the 19 upper root-x4 primary sextic heights."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticGrid import run as parent,problem,split,Q,H,FIXED,T,sigma,registry
import X4GridPrice as G
from PriceMitm import small_rows

CLOSED=[54,56,58,60,64,66,70,72,74,78,80,82,84,86,88,92,94,96,100]


def run():
    z=parent();ban=set(z['bans']);assert ban=={5,7} and set(CLOSED)<=set(z['open'])
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==6);sc=[2,6,2,719850697,4,p,6];assert sc==z['scope'] and z['owner']==Q
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000));rows={e:(x,y) for e,x,y in split(B,s,c,Q)}
    old,sm=G.branch,G.small_rows;G.small_rows=small_rows;out=[]
    try:
        for e in CLOSED:
            x,y=rows[e];f=H.get(e,());assert sigma(Q,e)%prod(f)==0 and all(registry()(q) for q in f)
            G.branch=lambda *_:(sc+[Q,e],B,x,y,b|set(f),ban)
            v=G.run(0,0);assert v['scope']==sc+[Q,e] and v['closed'];out.append(dict(height=e,**v))
    finally:G.branch,G.small_rows=old,sm
    return dict(scope=sc,owner=Q,live=z['open'],closed_heights=CLOSED,open=[k for k in z['open'] if k not in CLOSED],results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4SexticHighReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
