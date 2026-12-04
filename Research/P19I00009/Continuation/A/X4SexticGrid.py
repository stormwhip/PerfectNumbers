"""Coprime-debt local owner spectrum for x4 primary sextic."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import problem,split,sigma,registry,T,FIXED
from X8Abundance import classes,ratio
from X4OcticGrid import price

Q=25439
H={2:(1951,331711),4:(418810164654131521,),8:(19,1951,23059,34552981,331711,17902785996181),
   10:(397,1013,7151),12:(443,389845691),14:(31,1951,331711,54863115913591),16:(1427627,),18:(191,38039,4909601)}


def run():
    p,_,B,st,a=problem(4);_,st,c=next(v for v in split(B,st,a,p) if v[0]==6)
    assert c.d%Q==0 and registry()(Q) and sigma(p,6)%Q==0
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0))
    # h=6 at the first x4 owner does not emit 27. Reprove the 7 ban here
    # using the mandatory local owners, rather than assuming the global 3 bound.
    t=classes(B,st,c,n,{5});assert 7 not in n and 7 not in dict(st.exact) and t
    assert all(v*ratio(7,2)>2 for eu,(v,J) in t.items())
    ban={5,7};r=[]
    for e,ch,a in split(B,st,c,Q):
        h=H.get(e,());assert sigma(Q,e)%prod(h)==0 and all(registry()(q) for q in h)
        z=price(B,ch,a,b|set(h),ban);r.append(dict(height=e,**z))
    return dict(scope=[2,6,2,719850697,4,p,6],owner=Q,bans=sorted(ban),results=r,open=[x['height'] for x in r if not x['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4SexticGridReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
