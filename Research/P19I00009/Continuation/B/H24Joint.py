"""Exact h24 secondary root preparation and selective joint price."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H32Joint as B
from Scope import registry,seed
from Roles import T,S,known,part
from Mixed60 import abund
from PaidBank import cost
from PrimeFilter import accepts
from Low70 import prepare,reserve

A=4066565255627000056140703955834612214344106601653283450408593709217466094871365974971235530951
R5=(41,661,10547564603406781)
R25=(1201,390751,A)
PS=[2,4,6]
D=2123566936381630718440055952782142240021158081321449436800460246537387909406415553124326284914539570291203674805016334278770144671516875088329251
F={2:(31,18121,5986117,21372814711,108352456247246070919,D),4:(5,7621,28571),6:(239,7001,671609)}


def setup():
    prepare(2);old=B.O.owner_registry();new=registry((HERE/'H24RootPrime.json',HERE/'H24SecondaryPrimes.json'));B.O.owner_registry=lambda:lambda p:new(p) or old(p)
    r=seed(24);x,o,d=B.E.state(r)
    assert prod(R5)==part(S,5) and prod(R25)==part(S,25) and prod((*R5,*R25))==B.R.C.sigma(S,24)
    assert all(B.O.owner_registry()(q) for q in (*R5,*R25,*B.BASE)) and B.R.C.valuation(d,A)==1 and A%4==3 and B.E.split(r,A)==PS
    return r


def run(e,keys='TSA',p=None,d2=False):
    r=setup();assert e in PS;r[A]=e;f=F.get(e,())
    assert all(B.O.owner_registry()(a) for a in f) and B.R.C.sigma(A,e)%prod(f)==0
    if e==2:assert prod(f)==B.R.C.sigma(A,2)
    h=(*R5,*R25,*B.BASE,*f);s=[12,24,A,e]
    if p is not None:
        assert B.R.C.valuation(B.E.state(r)[2],B.P)==1 and p in B.E.split(r,B.P)
        r[B.P]=p;s.extend((B.P,p))
        ph=(*B.F.get(p,()),*{6:B.P6,8:B.P8}.get(p,()))
        assert all(B.O.owner_registry()(a) and B.R.C.sigma(B.P,p)%a==0 for a in ph);h=(*h,*ph)
    if d2:
        assert e==2 and B.R.C.valuation(B.E.state(r)[2],D)==1 and B.E.split(r,D)==[2]
        r[D]=2;s.extend((D,2))
    x,o,d=B.E.state(r);n=known(r,d,h);z=dict(scope=s,closed=True)
    if abund(r,d,n)>2:return dict(z,why='abundance')
    fixed=any(v%2 for v in r.values())
    if not fixed:
        y=reserve(r,n)
        if y['closed']:return dict(z,why='reserve',mass_floor=y['mass_floor'])
    mapping={'T':T,'S':S,'A':A,'P':B.P,'D':D};ts=tuple(mapping[k] for k in keys);z.update(closed=False,targets=ts)
    C=B.C;previous=C.V.cost,C.V.fermat
    try:
        C.V.fermat=accepts;raw=cost(r,ts,n,details=True)
        if raw is None:return dict(z,guard='owner_options')
        z['floor']=len(str(int(raw[0]/raw[1])))-1
        if fixed:return dict(z,closed=raw[0]>B.R.B,why='fixed_euler')
        if raw[0]<=B.R.B*raw[1]:return dict(z,guard='nonlinear')
        def memo(a,b,c=(),*,details=False):
            assert a==r and b==ts and tuple(c)==tuple(n) and details
            return raw
        C.V.cost=memo
        data=C.output(r,ts,n);env,pairs,free,_,cuts=C.project(data)
        scan=[] if free or data['named_open'] or data['interior'] else [C.carrier(data,j,w) for j,w in enumerate(env)]
    finally:C.V.cost,C.V.fermat=previous
    return dict(z,pairs=pairs,qcuts=cuts,free=len(free),named=len(data['named_open']),interior=len(data['interior']),
                carriers=[{k:v for k,v in a.items() if k!='remaining'} for a in scan],
                closed=not(free or data['named_open'] or data['interior'] or any(not a['complete'] or a['open'] for a in scan)))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('case',nargs='+');p.add_argument('--seconds',type=int,default=80);p.add_argument('--worker',action='store_true');a=p.parse_args()
    for c in a.case:
        if a.worker:
            e,*ks=c.split(':');args=ks[:1]+[int(x) for x in ks[1:]];print(json.dumps(run(int(e),*args),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,c,'--worker'],timeout=a.seconds)
                if z.returncode:print('OPEN guard',c,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',c,flush=True)
