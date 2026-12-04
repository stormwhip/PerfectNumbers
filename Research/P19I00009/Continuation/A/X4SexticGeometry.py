"""Exact zero-role geometry for additional x4 sextic Q heights."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticMore import U,small_rows,problem,split,Q,FIXED,T,sigma,registry,PrimeRegistry
from X4Parity import blocks
from X24Deep import discount_gate
import D2

H={42:(2449920991283,),44:(19,31,1951,23059,331711,3879302140968931),46:(U,)}


def run(e):
    path=Path(__file__).resolve().parent;z=json.loads((path/'OnlySexticRefinementReceipt.json').read_bytes())['x4'];sc=z['scope'];assert e in z['sextic_remaining'] and z['sextic_owner']==Q
    x=json.loads((path/'X4Sextic46Chain.json').read_bytes());R=PrimeRegistry({str(U):x});assert R(U);base=registry()
    def cert(q):return R(q) if q==U else base(q)
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==6);_,s,c=next(v for v in split(B,s,c,Q) if v[0]==e);assert sc==[2,6,2,719850697,4,p,6]
    f=H[e];assert sigma(Q,e)%prod(f)==0 and all(cert(q) for q in f)
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(f);n={q:T.R.C.valuation(c.d,q) for q in b if c.d%q==0}
    t=blocks(s,c,n);assert t is not None
    rows=dict(s.exact);ts=tuple(q for q,k in s.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k);g=discount_gate(B,rows,c,n);old=D2.small_rows,D2.registry;D2.small_rows,D2.registry=small_rows,lambda:cert
    try:v,_=D2.geometry(B,rows,c,ts,n,t,lambda q,k:g(q,k) and q not in (5,7) and sigma(q,k)%5 and sigma(q,k)%7)
    finally:D2.small_rows,D2.registry=old
    h=v['counts'];o=[len(v['interior']),len(v['exterior']),h['named_placement'],sum(h['ordinary_placement'])]
    return dict(scope=sc+[Q,e],closed=not any(o),surviving_roles=o,geometry_counts=h,floors=[v['raw_floor'],v['nonlin_floor']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',choices=tuple(H),type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4SexticGeometry{a.height}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
