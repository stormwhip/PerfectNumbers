"""Cartesian intersection of the two compulsory x4/Q2 owner restrictions."""
import argparse,json,sys
from itertools import product
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowTwo import A,D,F,FIXED,G,H,L,Q,T,problem,registry,sigma,small_rows
from X4Q2LowCut import run as prior_low
from X4Q2MiddleCut import run as prior_middle
from BigPrime import PrimeRegistry

FA={
    6:F[331711][6],
    10:(89,2069,286601959071341,551084089449849253,554565081382566277),
    12:(443,21841,29173,810757388559363410596679,7754816752911998633338041523633),
    36:(149,),
}


def run(enhance=False):
    d=Path(__file__).resolve().parent;lb=prior_low(False);mb=prior_middle(False);assert lb==json.loads((d/'X4Q2LowCutReceipt.json').read_bytes()) and mb==json.loads((d/'X4Q2MiddleCutReceipt.json').read_bytes());scope=lb['scope'];assert mb['scope']==scope
    ha=mb['branches']['331711']['remaining'];hb=lb['remaining'];pair=list(product(ha,hb));out=[]
    bank={str(z[0][0]):z for fn in ('X4LowTwoChains.jsonl','X4Q2LowNewChains.jsonl') for ln in (d/fn).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bank);r=registry();ck=lambda q:R(q) if str(q) in bank else r(q)
    p,_,B,s,c=problem(4);old=(L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,L.split,ck,small_rows,lambda:ck,small_rows
    try:
        for q,e in ((p,6),(Q,2)):_,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        assert scope==[2,6,2,719850697,4,p,6,Q,2] and c.d%331711==c.d%418699==0 and all(ck(q) for q in (331711,418699))
        known=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(H[2]);ban={5,7}
        for e,t,a in L.split(B,s,c,331711):
            if e not in ha:continue
            fa=FA.get(e,());assert sigma(331711,e)%prod(fa)==0 and all(ck(q) for q in fa)
            if e in (10,12):assert sigma(331711,e)==prod(fa)
            for k,v,b in L.split(B,t,a,418699):
                if k not in hb:continue
                fb=F[418699].get(k,());assert sigma(418699,k)%prod(fb)==0 and all(ck(q) for q in fb)
                nn=known|set(fa)|set(fb);n=tuple(sorted(q for q in nn if b.d%q==0));val={q:T.R.C.valuation(b.d,q) for q in n};co=A.classes(B,v,b,n,ban);sc=scope+[331711,e,418699,k]
                if not co:rec=dict(closed=True,reason='no local Euler cohort')
                else:
                    paid=min(b.x*b.d*prod(q**(K[0]-val[q]) for q,K in I.items()) for _,I in co.values());rec=dict(closed=paid>B,floor=len(str(paid))-1)
                    if enhance and not rec['closed'] and (e>=36 or k>=24):
                        G.branch=lambda *_:(sc,B,v,b,nn,ban);z=G.run(0,0);assert z['scope']==sc;rec['discounted']=z;rec['closed']=z['closed']
                out.append(dict(rec,scope=sc,heights=[e,k]));print(e,k,rec,file=sys.stderr,flush=True)
    finally:L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [tuple(z['heights']) for z in out]==pair
    rem=[z['heights'] for z in out if not z['closed']]
    return dict(scope=scope,owners=[331711,418699],heights=[ha,hb],initial=len(pair),remaining=rem,results=out,key=lb['key'],budget_exponent=lb['budget_exponent'],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--enhance',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.enhance)
    if a.check:assert z==json.loads(Path(__file__).with_name('X4Q2Joint'+('Enhanced' if a.enhance else '')+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
