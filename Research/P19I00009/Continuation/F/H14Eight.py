"""h14 P8 exact secondary spectrum and public-certified peeled Phi9 hints."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14 import setup,P,Q,F,G,E,O,R,exact_split,test
from H22 import abundant,I
from Roles import T,S,V,screen
from H54Tight import cost,accepts
from PrimeFilter import primes
import Carrier as C

J=(3,13339,189375283,219090601,478938007)

def ready():
    p,s,c,b=setup();assert 8 in s['spectrum']
    z=P**6+P**3+1;assert z*R.C.sigma(P,2)==R.C.sigma(P,8) and z%prod(J)==0
    assert all(O.owner_registry()(q) for q in J)
    r={**p,P:8};a=exact_split(r,Q,E.split(r,Q));assert a['spectrum']==[1,2,4,5,6,8] and a['first_unaffordable']==17
    return p,r,a,(*F,*G,*J)


def price(rows,h,mode='screen'):
    X,o,D=E.state(rows);a,ns=abundant(rows,h)
    if a>2:return dict(closed=True,why='abundance')
    es={r:E.split(rows,r) for r in ns};no=[p for p,e in es.items() if not e];oe=[p for p,e in es.items() if e and all(i%2 for i in e)]
    if no or len(oe)+sum(e%2 for e in rows.values())>1:return dict(closed=True,why='mandatory',empty=no,forced_euler=oe)
    ts=tuple(p for p in (T,S,P,Q) if p in rows and rows[p]>R.C.valuation(o,p));odd=any(e%2 for e in rows.values())
    ban=tuple(q for q in primes(1000) if q not in rows and q not in ns and q>2 and a*I(q,1 if not odd and q%4==1 else 2)>2)
    old,flt,rr=V.cost,V.fermat,V.ratio
    def ratio(q,e,t,g,r,z):
        if q in ban or any(R.C.sigma(q,e)%p==0 for p in ban):return None
        return rr(q,e,t,g,r,z)
    V.cost,V.fermat,V.ratio=cost,lambda p:p not in ban and accepts(p),ratio
    try:
        if mode=='screen':return dict(bans=ban,**screen(rows,ts,ns,layer='first'))
        d=C.output(rows,ts,ns);env,pair,free,scans,cuts=C.project(d)
        a=dict(bans=ban,interior=len(d['interior']),named=len(d['named_open']),free=len(free),env=list(map(len,env)),indices=[i for _,i,_ in d['blocks']],closed=False)
        if mode=='data':return d,env,free,ban,a
        return a
    finally:V.cost,V.fermat,V.ratio=old,flt,rr

if __name__=='__main__':
    p,r,a,h=ready();print(json.dumps(a),flush=True)
    for e in map(int,sys.argv[1:]):
        if e:assert e in a['spectrum'];w={**r,Q:e};scope=[12,14,P,8,Q,e]
        else:w=r;scope=[12,14,P,8]
        print(json.dumps(dict(scope=scope,**price(w,h))),flush=True)
