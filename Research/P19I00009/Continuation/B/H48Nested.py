"""Scoped exploration of authenticated h48 compulsory-owner descendants."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,subprocess,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48High import SHORT,E,O,R,S,P,seed,part,prep70
from H48Scout import F,K,P6,P8,reserve
from H58Narrow import Q
from Scope import registry
from Mixed60 import abund
from Roles import T,known,screen
from Carrier import output,project,carrier
from TightBank import cost
from PrimeFilter import accepts
import Roles

OCTIC=(19,11149804207,40568503867246440231841,45235464401387197426890170664283552147)
DECIC=(23,5171,4872809107,357327444123283055312762163240945366199150593274813763072145914469493423451406517365616631191234377945721)
MORE={1:(28476955709,4050847,32045068129),5:(3,5,7,97,139,646981,4024507,4050847,28476955709,32045068129,40043070799),8:OCTIC,10:DECIC}


def initial(a):
    prep70(2);old=O.owner_registry();addition=registry(tuple(HERE/f for f in ('H48OcticPrimes.json','H48DecicPrime.json','H48P1Q6Prime.json'))); O.owner_registry=lambda: lambda p: old(p) or addition(p)
    r=seed(48);assert a in E.split(r,P)
    r[P]=a; _,_,D=E.state(r);q={5:40043070799,8:OCTIC[-1],10:DECIC[-1]}.get(a,Q.get(a))
    if a in (8,10):
        fact=MORE[a]; raw=part(P,9) if a==8 else R.C.sigma(P,a)
        assert prod(fact)==raw and all(O.owner_registry()(t) for t in fact)
    assert O.owner_registry()(q) and R.C.valuation(D,q)==1
    assert prod(SHORT)==part(S,7) and all(O.owner_registry()(p) for p in SHORT)
    return r,q,E.split(r,q)


def run(a,b,variant):
    r,q,ax=initial(a);assert b in ax;r[q]=b;_,out,D=E.state(r)
    extra=tuple(set(SHORT)|{378869}|set(F.get(a,()))|set(MORE.get(a,()))|set(K.get((a,b),()))|set({6:P6,8:P8}.get(a,())))
    ts=(T,S); tail={'pair':(),'primary':(P,),'latest':(q,),'both':(P,q)}[variant]
    ts+=tuple(k for k in tail if r[k]>R.C.valuation(out,k))
    key=[12,48,P,a,q,b]; n=known(r,D,extra)
    ratio=abund(r,D,n)
    if ratio>2:return dict(scope=key,closed=True,why='abundance',lower=[ratio.numerator,ratio.denominator])
    if not any(x%2 for x in r.values()) and (z:=reserve(r,n))['closed']:return dict(scope=key,**z)
    old,oldf=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
    try:
        z=screen(r,ts,extra,layer='first')
        if z['closed'] or any(x%2 for x in r.values()):return dict(scope=key,**z)
        v=cost(r,ts,n,details=True)
        if v is None or v[0]<=R.B*v[1]:return dict(scope=key,**z)
        data=output(r,ts,n)
    finally:Roles.V.cost,Roles.V.fermat=old,oldf
    env,pairs,free,_,_=project(data); left=len(data['named_open'])+len(data['interior'])+len(free)
    stat=[] if left else [carrier(data,i,g,budget=350000) for i,g in enumerate(env) if g]
    return dict(scope=key,floor=z['floor'],named=len(data['named_open']),interior=len(data['interior']),free=len(free),
                pairs=pairs,carriers=[(x['complete'],x['open'],x['stats']) for x in stat],
                closed=not left and all(x['complete'] and not x['open'] for x in stat))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('a',type=int);p.add_argument('b',type=int,nargs='*');p.add_argument('--worker',action='store_true');p.add_argument('--variant',choices=('pair','primary','latest','both'),default='both');p.add_argument('--seconds',type=int,default=49);u=p.parse_args()
    if u.worker:
        b,=u.b;print(json.dumps(run(u.a,b,u.variant),sort_keys=True),flush=True)
    else:
        _,q,ax=initial(u.a)
        for b in u.b or ax:
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(u.a),str(b),'--variant',u.variant,'--worker']
            try:subprocess.run(cmd,check=True,timeout=u.seconds)
            except subprocess.TimeoutExpired:print(json.dumps(dict(scope=[12,48,P,u.a,q,b],status='TIMEOUT')),flush=True)
            except subprocess.CalledProcessError:print(json.dumps(dict(scope=[12,48,P,u.a,q,b],status='GUARD')),flush=True)
