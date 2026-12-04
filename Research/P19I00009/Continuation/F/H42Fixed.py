"""Explore fixed Euler h42 L1/L9 with exact support bans, unshared scout."""
import json,sys
from math import prod
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Abundance import run, promote,HINTS,E,R,V,P,seed
from H42Nested import registry,O
from H54Tight import cost,accepts
from Roles import known,T,S,screen,V as bank
from PrimeFilter import primes
from Close64 import exact_split

Q=3922790083
F4=(11,41,61,131,65705632821897758529735619185541)
F6=(29,132749807)
HINTS=(*HINTS,*F4,*F6)


def cheap(rows):
    w=promote(rows)
    if w['closed']:return w,()
    rows=w['rows'];X,o,D=E.state(rows);ns=known(rows,D,HINTS)
    base=Fraction(o,X)
    for p in ns:
        c=V(D,p);e=c+c%2;base*=Fraction(R.C.sigma(p,e),p**e)
    bans=tuple(p for p in primes(1000) if p>2 and p not in rows and p not in ns and base*Fraction(R.C.sigma(p,2),p*p)>2)
    U=R.B//(X*D)
    for p in ns:
        c=V(D,p);ok=False
        for e in range(c+c%2,U.bit_length()+2,2):
            if p**(e-c)>U:break
            sig=R.C.sigma(p,e)
            if all(V(o,t)+V(sig,t)<=a for t,a in rows.items()) and all(sig%y for y in bans):ok=True;break
        if not ok:return dict(closed=True,why='mandatory_owner_no_height',owner=p),bans
    return w,bans


def split(e):
    sp=run();assert e in (1,9)
    here=Path(__file__).resolve().parent;r=registry((here/'H42Primes.json',here/'H42FixedPrimes.json'));O.owner_registry=lambda:r
    assert all(r(p) for p in (*F4,*F6)) and prod(F4)==R.C.sigma(Q,4) and R.C.sigma(Q,6)%prod(F6)==0
    rows={**seed(42),P:e};z=exact_split(rows,Q,sp[e]['spectrum']);done={};stay={}
    for h in z['spectrum']:
        w,bans=cheap({**rows,Q:h})
        if w['closed']:done[h]=w.get('why','abundance')
        else:stay[h]=(w,bans)
    return z,done,stay


def price(data,e,h,wide=False):
    z,done,stay=data;assert h in stay
    w,bans=stay[h];rows=w['rows'];X,o,D=E.state(rows);ns=known(rows,D,HINTS)
    ts=tuple(p for p in ((T,S,P,Q) if wide else (T,S,Q)) if V(o,p)<rows[p]);a,b,c=bank.ratio,bank.fermat,bank.cost
    def ratio(p,k,tt,gg,rr,out):
        s=R.C.sigma(p,k)
        if p in bans or any(s%y==0 for y in bans):return None
        return a(p,k,tt,gg,rr,out)
    bank.ratio,bank.fermat,bank.cost=ratio,lambda p:p not in bans and accepts(p),cost
    try:v=screen(rows,ts,ns,layer='first')
    finally:bank.ratio,bank.fermat,bank.cost=a,b,c
    return dict(scope=[12,42,P,e,Q,h],bans=bans,**v)

if __name__=='__main__':
    e,*hs=map(int,(x for x in sys.argv[1:] if x!='--wide'));a=split(e);z,d,s=a
    print(json.dumps(dict(split=z,excluded=d,remaining=list(s))),flush=True)
    for h in hs:print(json.dumps(price(a,e,h,'--wide' in sys.argv)),flush=True)
