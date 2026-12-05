"""Exact h28 small-minimum scout under each authenticated parent role."""
import sys,json
from pathlib import Path
from math import prod
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H28 import setup,P,F,O,R,E
from Close64 import exact_split
from Roles import known,T,S,V,screen
from H54Tight import cost,accepts,evaluate
from PrimeFilter import primes

Q=F[-2]
A=(2,3,61,281,75616811)
B=(2,33529721,4674132513101)
C=(3,19)
D=(5,11,120391)
val=R.C.valuation
I=lambda p,e:Fraction(R.C.sigma(p,e),p**e)


def cheap(rows,h):
    X,o,d=E.state(rows);n=known(rows,d,h);a=Fraction(o,X);rt=[];odd=any(v%2 for v in rows.values())
    for p in n:
        c=val(d,p);k=c+c%2;a*=I(p,k)
        if not odd and p%4==1:rt.append(I(p,c+(1-c)%4)/I(p,k))
    a*=min([Fraction(1),*rt]);ban=tuple(p for p in primes(500) if p>2 and p not in n and p not in rows and a*I(p,1 if not odd and p%4==1 else 2)>2)
    return a,n,ban


def build(e):
    r,s=setup();reg=O.owner_registry();assert all(reg(q) for q in (*A,*B,*C,*D))
    assert (P+1)%prod(A)==0 and Q+1==prod(B) and R.C.sigma(Q,2)%prod(C)==0 and R.C.sigma(Q,4)%prod(D)==0
    assert e in (1,2) and e in s['spectrum'];r[P]=e
    z=exact_split(r,Q,E.split(r,Q));h=(*F,*A,*B,*C,*D);cut=[];remaining=[]
    for j in z['spectrum']:
        u,_,_=cheap({**r,Q:j},h);(cut if u>2 else remaining).append(j)
    return r,z,h,cut,remaining


def pr(r,h,j):
    rows={**r,Q:j};X,o,d=E.state(rows);a,n,b=cheap(rows,h)
    assert a<=2
    t=tuple(p for p in (T,S,P,Q) if val(o,p)<rows[p]);f,c,v=V.fermat,V.cost,V.ratio
    def ratio(p,k,tt,gg,rr,out):
        if p in b or any(R.C.sigma(p,k)%q==0 for q in b):return None
        return v(p,k,tt,gg,rr,out)
    V.fermat,V.cost,V.ratio=lambda p:p not in b and accepts(p),cost,ratio
    try:return screen(rows,t,n,layer='first')
    finally:V.fermat,V.cost,V.ratio=f,c,v

if __name__=='__main__':
    e,*es=map(int,sys.argv[1:]);r,s,h,c,o=build(e);print(json.dumps(dict(scope=[12,28,P,e],split=s,abundance_closed=c,remaining=o,closed=False)),flush=True)
    for j in es:
        assert j in o;print(json.dumps(dict(scope=[12,28,P,e,Q,j],**pr(r,h,j))),flush=True)
