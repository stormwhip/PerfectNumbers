"""Paid joint owner-height partition of anchor-2/x4 primary octic."""
import argparse,json,sys
from math import isqrt,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4GridPrice import P,Q,advance,cert,T,classes,sigma,problem,FIXED,OUTPUT
from X4Parity import blocks,minimum
from X8Abundance import ratio
from Scout import split

F=(3,3,19,2179,44558947,P,Q)


def branch():
    p,_,B,st,a=problem(4);st,c=advance(B,st,a,p,8)
    assert sigma(p,8)%prod(F)==0 and sigma(p,2)==3*44558947*P*Q
    assert all(cert(q) for q in F) and c.d%27==0 and all(c.d%r==0 for r in (13,43))
    import H6LocalBans
    assert H6LocalBans.run()['whole_h6_forbids']==5
    bank=set(FIXED[4])|set(F)|set(T.O.primes(3000));n=tuple(sorted(q for q in bank if c.d%q==0));
    m=classes(B,st,c,n,{5,7});assert m
    E={17,23,29,31};assert E.isdisjoint(n) and E.isdisjoint(dict(st.exact))
    assert all(v*ratio(r,1 if eu is None and r%4==1 else 2)>2 for r in E for eu,(v,_) in m.items())
    return [2,6,2,719850697,4,p,8],B,st,c,bank,E|{5,7}


def price(B,st,c,bank,ban):
    if any(c.sigma%q==0 for q in ban):return dict(closed=True,banned_output=True)
    n={q:T.R.C.valuation(c.d,q) for q in bank if c.d%q==0};assert all(cert(q) for q in n)
    k=blocks(st,c,n);r=[1 if isqrt(Z)**2==Z else minimum(Z,d) for d,Z in k] if k is not None else []
    P=prod(r);out=[]
    for eu,(_,J) in classes(B,st,c,tuple(sorted(n)),ban).items():
        x=c.x*c.d*prod(q**(E[0]-n[q]) for q,E in J.items());x*=P//max(r,default=1) if eu is None and not st.euler else P
        out.append((eu,x))
    return dict(closed=all(x>B for u,x in out),floors=[[u,len(str(v))-1] for u,v in out])


def run():
    sc,B,st,c,b,ban=branch();res=[];parent=[]
    for e,ch,a in split(B,st,c,P):
        z=price(B,ch,a,b,ban);parent.append(dict(height=e,**z))
        if z['closed']:continue
        assert a.d%Q==0
        for f,s,u in split(B,ch,a,Q):res.append(dict(pair=[e,f],**price(B,s,u,b,ban)))
    return dict(scope=sc,axes=[P,Q],bans=sorted(ban),parent=parent,results=res,open=[q['pair'] for q in res if not q['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4OcticGridReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
