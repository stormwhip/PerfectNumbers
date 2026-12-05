"""Exact candidate R split at the final Q4/G6/P2 branch."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H32Joint as B
from Scope import registry
from Roles import T,S,known,part
from Mixed60 import abund
from TightBank import cost
from PaidBank import cost as paid_cost
from PrimeFilter import accepts
from Low70 import reserve

A=495540051491
F={2:(7,181,193812109417678351519),4:(5,751,15461,12461567527781,83347936037687790988352291),6:(2007365072935559,3431523617202172548888413,2149607724867747661207610051791)}


def seed():
    r={**B.setup(),B.Q:4,B.G:6,B.P:2};old=B.O.owner_registry();new=registry((HERE/'H32LastRPrimes.json',));B.O.owner_registry=lambda:lambda p:new(p) or old(p)
    assert B.O.owner_registry()(A) and B.R.C.valuation(B.E.state(r)[2],A)==1
    h=(*B.S3,*B.S11,*B.S33,*B.BASE,*B.QPEEL[4],*B.GPEEL[6],7,646981,4024507,40043070799)
    assert all(B.O.owner_registry()(p) for p in h) and prod(h[-4:])==B.R.C.sigma(B.P,2)
    for p,e in ((B.Q,4),(B.G,6)):assert B.R.C.sigma(p,e)%prod(B.QPEEL[e] if p==B.Q else B.GPEEL[e])==0
    return r,h


def run(e,keys='TSG'):
    r,h=seed();assert e in B.E.split(r,A);r[A]=e
    f=F.get(e,());assert B.R.C.sigma(A,e)%prod(f)==0 and all(B.O.owner_registry()(p) for p in f)
    if f:assert B.R.C.sigma(A,e)==prod(f)
    x,o,d=B.E.state(r);n=known(r,d,(*h,*f));s=[12,32,B.Q,4,B.G,6,B.P,2,A,e];z=dict(scope=s,closed=True)
    if abund(r,d,n)>2:return dict(z,why='abundance')
    y=reserve(r,n)
    if y['closed']:return dict(z,why='reserve',mass_floor=y['mass_floor'])
    ks={'T':T,'S':S,'G':B.G,'Q':B.Q,'A':A,'P':B.P};ts=tuple(ks[k] for k in keys);z.update(closed=False,targets=ts)
    raw=paid_cost(r,ts,n,details=True)
    if raw is None:return dict(z,guard='owner_options')
    z['floor']=len(str(int(raw[0]/raw[1])))-1
    if raw[0]<=B.R.B*raw[1]:return dict(z,guard='nonlinear')
    C=B.C;saved=C.V.cost,C.V.fermat
    def memo(a,b,c=(),*,details=False):
        assert a==r and b==ts and tuple(c)==tuple(n) and details
        return raw
    try:
        C.V.cost,C.V.fermat=memo,accepts
        data=C.output(r,ts,n);env,pairs,free,_,cuts=C.project(data)
        scans=[] if free or data['named_open'] or data['interior'] else [C.carrier(data,j,w) for j,w in enumerate(env)]
    finally:C.V.cost,C.V.fermat=saved
    return dict(z,pairs=pairs,qcuts=cuts,free=len(free),named=len(data['named_open']),interior=len(data['interior']),
                carriers=[{k:v for k,v in a.items() if k!='remaining'} for a in scans],
                closed=not(free or data['named_open'] or data['interior'] or any(not a['complete'] or a['open'] for a in scans)))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('case',nargs='+');p.add_argument('--seconds',type=int,default=80);p.add_argument('--worker',action='store_true');a=p.parse_args()
    for c in a.case:
        if a.worker:
            e,*keys=c.split(':');print(json.dumps(run(int(e),*keys),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,c,'--worker'],timeout=a.seconds)
                if z.returncode:print('OPEN guard',c,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',c,flush=True)
