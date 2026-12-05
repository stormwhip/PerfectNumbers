"""Exact h42 L5 fixed-Euler abundance bans and 3-receiver emitter rules."""
import json,sys
from pathlib import Path
from fractions import Fraction
from math import prod, gcd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Abundance import run, promote, HINTS, E, R, V, P, seed
from Close64 import exact_split
from H54Tight import cost,accepts
from Roles import T,S,screen,V as bank
from Roles import known
from PrimeFilter import primes


def options(r):
    X,o,D=E.state(r); ns=known(r,D,HINTS)
    L=Fraction(o,X)*prod(Fraction(R.C.sigma(p,V(D,p)+V(D,p)%2),p**(V(D,p)+V(D,p)%2)) for p in ns)
    banned=tuple(p for p in primes(1000) if p>2 and p not in ns and p not in r and
                 L*Fraction(R.C.sigma(p,2),p*p)>2)
    # Since N has exactly 3² and fixed rows return only one 3, exactly one
    # remaining owner can return one 3. For ordinary p, this requires p≡1 mod3
    # and e+1 divisible by 3 but not 9. This costs at least p². For p≡2 mod3
    # each odd sigma-length returns zero 3. The all-exact odd Euler is fixed.
    g=r[3]-V(o,3);assert g in (0,1) and r[P]==5
    cap=R.B//(X*D);choices={};excluded={};v3=[]
    for p in ns:
        c=V(D,p);e0=c+c%2;options=[]
        for e in range(e0,cap.bit_length()+2,2):
            if p**(e-c)>cap:break
            s=R.C.sigma(p,e)
            if any(V(s,t)+V(o,t)>h for t,h in r.items()) or any(s%q==0 for q in banned):continue
            scale=Fraction(R.C.sigma(p,e),p**e)/Fraction(R.C.sigma(p,e0),p**e0)
            if L*scale>2:continue
            options.append(e)
            if V(s,3):
                assert p%3==1 and (e+1)%3==0 and (e+1)%9!=0
                v3.append(p)
        if not options:excluded[p]=True
        choices[p]=options
    return dict(scope=[12,42,P,5,3,2],banned=banned,options=choices,known_receiver3=sorted(set(v3)),
                named_no_option=sorted(excluded),closed=bool(excluded),missing3=g)


def check():
    run();rows={**seed(42),P:5};z=promote(rows);assert not z['closed'] and z['fixed']=={3:2}
    w=options(z['rows']);assert w['missing3']==1;return w

def branch():
    prep=check();r={**seed(42),P:5,3:2};q=3922790083
    sp=exact_split(r,q,E.split(r,q));ban=prep['banned'];cut=[];rem=[]
    for e in sp['spectrum']:
        s=R.C.sigma(q,e);bad=[p for p in ban if s%p==0]
        if bad:cut.append((e,bad))
        else:rem.append(e)
    return r,q,sp,cut,rem

if __name__=='__main__':
    if sys.argv[1:]:
        r,q,sp,cut,rem=branch();print(json.dumps(dict(split=sp,excluded=cut,remaining=rem)),flush=True)
        if sys.argv[1:]!=['--branch']:
            of,oc=bank.fermat,bank.cost;bank.fermat,bank.cost=accepts,cost
            try:
                for e in map(int,sys.argv[1:]):
                    assert e in rem
                    w={**r,q:e};X,o,D=E.state(w);ns=known(w,D,HINTS)
                    a=promote(w)
                    if a['closed']:z=dict(closed=True,why='abundance')
                    else:
                        t=tuple(p for p in (T,S,P,q) if V(o,p)<w[p]);z=screen(w,t,ns,layer='first')
                    print(json.dumps(dict(scope=[12,42,P,5,3,2,q,e],**z)),flush=True)
            finally:bank.fermat,bank.cost=of,oc
    else:
        z=check();print(json.dumps({**z,'options':{p:list(map(int,e)) if len(e)<12 else [len(e),e[0],e[-1]] for p,e in z['options'].items()}}),flush=True)
