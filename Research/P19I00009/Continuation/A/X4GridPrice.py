"""Tight exact price of selected joint x4-square children, not whole credit."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Grid import P,Q,FIXED,OUTPUT,T,problem,registry,classes,run as grid
from X4Local import sigma
from Terminals import V
from X8Further import certify as default_cert
from Scout import admissible_ratio,small_rows
from X24Deep import discount_gate

CERT={1899740815646171396461:(31662346927436189941,),31662346927436189941:(13691,3414757),
      18178585279268203483247259427:(7403556146064893,)}
H={P:{2:(3,19,151,11467429,11997645044320567,1899740815646171396461),12:(223117649,),
      16:(1667,10949,495109),18:(457,3474607,7082099),22:(277,6947,313721)},
   Q:{2:(3,103,1300751084639458399,18178585279268203483247259427),6:(71,2339),
      8:(3,3,19,181,19801),10:(11,89,2531,8713),16:(19409683,),18:(696313,),22:(47,)}}


def cert(p):
    if p not in CERT:return default_cert(p)
    fs=CERT[p];F=prod(fs)
    assert (p-1)%F==0 and F*F>p and all(cert(q) for q in fs)
    return all(any(pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1 for a in range(2,64)) for q in fs)


def advance(B,st,a,p,e):
    assert cert(p) and a.d%p==0 and p not in dict(st.exact)
    for ch in V._split(st,a,p,B):
        if dict(ch.exact)[p]!=e:continue
        c=V._arithmetic(ch)
        if not c.conflict and c.x*c.d<=B and c.sigma<=2*c.x:return ch,c
    raise AssertionError('joint child invalid')


def branch(e,f):
    z=grid();assert [e,f] in z['open'];p,_,B,st,a=problem(4)
    st,a=advance(B,st,a,p,2);st,a=advance(B,st,a,P,e);st,c=advance(B,st,a,Q,f)
    bank=set(FIXED[4])|set(OUTPUT[4][2])|set(T.O.primes(3000))
    for q,h in ((P,e),(Q,f)):
        hs=H[q].get(h,());assert sigma(q,h)%prod(hs)==0 and all(cert(r) for r in hs)
        if h==2:assert sigma(q,h)==prod(hs)
        bank.update(hs)
    return z['scope']+[P,e,Q,f],B,st,c,bank,set(z['bans'])


def run(e,f):
    scope,B,st,c,bank,bans=branch(e,f);assert not st.euler
    n={q:T.R.C.valuation(c.d,q) for q in bank if c.d%q==0};assert all(cert(q) for q in n)
    src=classes(B,st,c,tuple(sorted(n)),bans)
    def topup(J):return prod(q**(E[0]-n[q]) for q,E in J.items())
    if not src:return dict(scope=scope,closed=True,reason='no local Euler placement')
    pre=min(topup(J) for v,J in src.values());px=c.x*c.d*pre
    if px>B:return dict(scope=scope,closed=True,reason='paid support',floor=len(str(px))-1)
    D=c.d//prod(q**v for q,v in n.items());bl=[gcd(D,sigma(q,k)) for q,k in st.exact]
    cap=B//(c.x*(c.d//max(bl))*pre) if prod(bl)==D and all(gcd(Z,W)==1 for i,Z in enumerate(bl) for W in bl[i+1:]) else B//(c.x*pre)
    rows=dict(st.exact);ts=tuple(r for r,k in st.exact if r>(B//c.x).bit_length()+1 and c.sigma%r**k)
    old,reg,sm,hi=T.ratio,T.O.owner_registry,T.small_rows,T.high
    lit=B//px;ini=discount_gate(B,rows,c,n)
    def gate(q,k):
        if q in bans or not ini(q,k):return False
        w=q**k
        if w<=lit:return True
        v=T.R.C.valuation(c.d,q)
        return v<=k and c.x*(c.d//q**v)*w*pre<=B
    def net(q,k,ts,gs,rs,out):
        if q in bans or any(sigma(q,k)%r==0 for r in bans):return None
        if q not in n and not gate(q,k):return None
        return admissible_ratio(q,k,ts,gs,rs,out)
    T.ratio,T.O.owner_registry=net,lambda:cert
    T.small_rows=lambda ts,gs,k,C:small_rows(T,ts,gs,k,min(C,cap),gate)
    T.high=lambda q,g,C,d,eu:hi(q,g,min(C,cap),d,eu)
    try:v=T.cost(rows,ts,hints=tuple(n))
    finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,sm,hi
    if v is None:return dict(scope=scope,closed=False,reason='ordinary vacancy; named Euler still possible')
    return dict(scope=scope,closed=min(v[:2])>B,floors=[len(str(int(x)))-1 for x in v[:2]])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pair',nargs=2,type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(*a.pair)
    if a.check:assert z==json.loads(Path(__file__).with_name('X4GridPrice'+'x'.join(map(str,a.pair))+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
