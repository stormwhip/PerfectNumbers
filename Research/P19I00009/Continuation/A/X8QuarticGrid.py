"""Joint mandatory-owner local partition of anchor-2/x8 primary quartic."""
import argparse,json,sys
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8Abundance import run as abundance,classes,problem,split,registry,sigma,T
from X4Parity import blocks,minimum

P,Q=558674401,81241571


def branch():
    z=abundance();assert z['owner_exact']==4
    p,_,B,st,a=problem(8);_,st,a=next(v for v in split(B,st,a,p) if v[0]==4);_,st,c=next(v for v in split(B,st,a,3) if v[0]==4)
    assert sigma(p,4)%(P*Q)==0 and all(registry()(q) and c.d%q==0 for q in (P,Q))
    return z['scope']+[3,4],B,st,c,(set(z['mandatory'])-{3})|{P,Q}|set(T.O.primes(3000)),set(z['bans'])


def price(B,st,c,bank,ban):
    n={q:T.R.C.valuation(c.d,q) for q in bank if c.d%q==0};assert all(registry()(q) for q in n)
    if any(c.sigma%q==0 for q in ban):return dict(closed=True,banned_output=True)
    z=blocks(st,c,n)
    r=[1 if isqrt(Z)**2==Z else minimum(Z,k) for k,Z in z] if z is not None else []
    P=prod(r);out=[]
    fixed_euler=next((q for q,e in st.exact if e%2),None)
    for eu,(_,J) in classes(B,st,c,tuple(sorted(n)),ban).items():
        if eu is None and fixed_euler is not None:eu=fixed_euler
        v=c.x*c.d*prod(q**(E[0]-n[q]) for q,E in J.items())
        v*=P//max(r,default=1) if eu is None and not st.euler else P
        out.append((eu,v))
    return dict(closed=all(v>B for _,v in out),floors=[[eu,len(str(v))-1] for eu,v in out])


def run():
    sc,B,st,c,bank,bans=branch();out=[];parent=[];r={}
    for e,ch,a in split(B,st,c,P):
        p=price(B,ch,a,bank,bans);parent.append([e,p]);
        if p['closed']:continue
        assert a.d%Q==0
        R=[]
        for j,s,d in split(B,ch,a,Q):
            z=price(B,s,d,bank,bans);R.append([j,z])
            if not z['closed']:out.append([e,j]);print(e,j,z,flush=True,file=sys.stderr)
        r[str(e)]=R
    return dict(scope=sc,axes=[P,Q],parents=parent,results=r,open=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8QuarticGridReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
