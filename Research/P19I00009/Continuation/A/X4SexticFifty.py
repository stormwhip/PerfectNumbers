"""Full exact x4 primary-sextic Q=25439 height fifty exclusion."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticMore import H,small_rows,problem,split,Q,FIXED,T,sigma,registry
from X4Parity import blocks
from X24Deep import discount_gate
import D2


def run():
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==6);_,s,c=next(v for v in split(B,s,c,Q) if v[0]==50)
    scope=[2,6,2,719850697,4,p,6];z=json.loads(Path(__file__).with_name('X4SexticMoreReceipt.json').read_bytes());assert z['scope']==scope and z['owner']==Q and 50 in z['open']
    fs=H[50];assert sigma(Q,50)%prod(fs)==0 and all(registry()(q) for q in fs)
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(fs);n={q:T.R.C.valuation(c.d,q) for q in b if c.d%q==0}
    t=blocks(s,c,n);assert [k for k,_ in t]==[17,51,7,7]
    rows=dict(s.exact);ts=tuple(q for q,k in s.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k);g=discount_gate(B,rows,c,n);old=D2.small_rows;D2.small_rows=small_rows
    try:v,_=D2.geometry(B,rows,c,ts,n,t,lambda q,k:g(q,k) and q not in (5,7) and sigma(q,k)%5 and sigma(q,k)%7)
    finally:D2.small_rows=old
    assert not v['interior'] and not v['exterior'] and v['counts']['named_placement']==0 and not any(v['counts']['ordinary_placement'])
    return dict(scope=scope+[Q,50],closed=True,geometry_counts=v['counts'],floors=[v['raw_floor'],v['nonlin_floor']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4SexticFiftyReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
