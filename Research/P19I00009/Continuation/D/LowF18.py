"""Offline low f18 compulsory support screens. Unknown leaves are explicit."""
import argparse,json,sys
from fractions import Fraction
from functools import cache
from math import gcd,prod
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'C'))
from Scope import B,T,S,factors,init,prime,prime64,scope,VP

@cache
def sigma(p,e): return (p**(e+1)-1)//(p-1)

@cache
def ratio(p,e): return Fraction(sigma(p,e),p**e)

def state(rows):
    X=prod(p**e for p,e in rows.items());Y=prod(sigma(p,e) for p,e in rows.items());odd=Y//(Y&-Y)
    D=odd//gcd(odd,X); eus=[(p,e) for p,e in rows.items() if e%2]
    if len(eus)>1 or any(p%4!=1 or e%4!=1 for p,e in eus) or Y%4==0:return None
    if any(odd%p**(e+1)==0 for p,e in rows.items()) or X*D>B or Y>2*X:return None
    return X,Y,D

def exponents(rows,p,bans=(),*,auth=prime):
    assert auth(p) and p not in rows
    X,_,D=state(rows); c=VP(D,p); assert c
    m=X*D; e=c; live=[]; z=prod(bans)
    while m<=B:
        if (e%2==0 or p%4==e%4==1 and all(a%2==0 for a in rows.values())) and gcd(sigma(p,e),z)==1 and state(rows|{p:e}):live.append(e)
        m*=p;e+=1
    assert m//p<=B<m
    return c,e,live

PRIMES=tuple(p for p in range(3,1000,2) if prime64(p))

def support(rows,extra,*,auth=prime):
    state0=state(rows)
    if not state0:return {'closed':True,'why':'state'}
    X,Y,D=state0
    owned={p:VP(D,p) for p in sorted(set(PRIMES)|set(extra)) if D%p==0};assert all(auth(p) and p not in rows for p in owned)
    eu=any(e%2 for e in rows.values()); cases=[None,*[p for p in owned if p%4==1 and not eu]]
    lower=Fraction(Y,X);bans=set();mins={}; caps={p:e-VP(Y,p) for p,e in rows.items()}
    while True:
        old=set(bans); mins={}; bad={}
        for owner in cases:
            values={}
            for p,c in owned.items():
                e=c+(1-c)%4 if p==owner else c+c%2
                step=4 if p==owner else 2
                while X*D*p**(e-c)<=B:
                    z=sigma(p,e)
                    if all(z%q for q in bans) and all(z%q**(g+1) for q,g in caps.items()):
                        values[p]=e;break
                    e+=step
                else:break
            if len(values)<len(owned):bad[str(owner)]='owner vacancy';continue
            v=lower*prod(ratio(p,e) for p,e in values.items());m=X*D*prod(p**(e-owned[p]) for p,e in values.items())
            if v>2 or m>B:bad[str(owner)]='abundance' if v>2 else 'mass';continue
            mins[owner]=(v,values)
        if not mins:return {'closed':True,'why':'all Euler roles contradicted','roles':bad}
        for q in PRIMES:
            if q in rows or q in owned or q in bans:continue
            if all(v*ratio(q,1 if a is None and not eu and q%4==1 else 2)>2 for a,(v,_) in mins.items()):bans.add(q)
        if any(D%q==0 for q in bans):return {'closed':True,'why':'compelled absent'}
        if bans==old:break
    return {'closed':False,'bans':sorted(bans),'owners':{str(p):c for p,c in owned.items()},'roles':{str(a):{'lower':float(v),'minima':val} for a,(v,val) in mins.items()},'contradicted':bad}

def run(h):
    init();rows=scope(h); ff=factors(h);v=support(rows,ff)
    if v['closed']:return {'scope':[18,h],'closed':True,'root':v}
    out=[]
    for p in sorted(ff):
        if state(rows)[2]%p:continue
        c,tail,live=exponents(rows,p,v['bans']);left=[];cut=[]
        for e in live:
            z=support(rows|{p:e},ff)
            (cut if z['closed'] else left).append(e)
        out.append(dict(owner=p,incoming=c,tail=tail,total=len(live),closed=cut,remaining=left))
    return dict(scope=[18,h],closed=any(not q['remaining'] for q in out),root=v,axes=out)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('h',nargs='*',type=int);a=ap.parse_args()
    for h in a.h or (2,4,6):print(json.dumps(run(h),sort_keys=True),flush=True)
