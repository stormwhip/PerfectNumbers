"""Exact factor and carrier preparation for f12 / h8."""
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

A=101704394863
ROOT=(3,3,7,7,37,829,138739,42003469,10191858769,A)
F={2:(3,8161,25339,16673444803009),4:(11,31,311,25601,39408253015860694250722499770892491),
   6:(7,71,239,42323,1019142711974087,3788047582777532369,57023931695948780069459),
   8:(3,3,8161,25339,16673444803009,20919834791720461,17634323981491557579478329233022599322837667935079)}


EXTRA={10:(227393,1781363,72226309),12:(1007644211159,),16:(3299,),18:(15209653,),20:(7,71,239,42323,1019142711974087,3788047582777532369,57023931695948780069459,179511802219),22:(12973,18852181),26:(3,3,3,8161,25339,16673444803009,20919834791720461,17634323981491557579478329233022599322837667935079),28:(59,349),30:(683,),32:(227393,1781363,72226309,67,11617,926179,2302411,81832213),36:(55057,4319233),42:(629779,9217739),46:(283,9500299)}

QF={(2,1):(5,53,47389,663853),(2,2):(3,73,57457,22093453694853995977),
    (4,2):(3,37,67,400903,1647900451,316086760457997578819070603687505357138889576121493),
    (6,2):(3251728786064231912774771950757908573644622141,),
    (8,2):(3,7,7,199,490081173086437,321747566727610730125231,67416147269385320834842055059920479362244777084752458031),
    (8,4):(2131,),(8,6):(1499,)}


def setup():
    prepare(2);old=B.O.owner_registry();new=registry((HERE/'H08LowPrimes.json',HERE/'H08OcticPrime.json',HERE/'H08ChildPrimes.json',HERE/'H08OcticQ2Primes.json'));B.O.owner_registry=lambda:lambda p:new(p) or old(p)
    r=seed(8);d=B.E.state(r)[2]
    assert B.R.C.sigma(S,8)==prod(ROOT) and all(B.O.owner_registry()(p) for p in (*B.BASE,*ROOT))
    assert A%4==3 and B.R.C.valuation(d,A)==1 and B.E.split(r,A)==list(range(2,63,2))
    return r


def run(e,keys='TSA',p=None,qe=None):
    r=setup();assert e in B.E.split(r,A);r[A]=e
    f=F.get(e,());h=(*ROOT,*B.BASE,*f);s=[12,8,A,e]
    if f:assert prod(f)==B.R.C.sigma(A,e) and all(B.O.owner_registry()(q) for q in f)
    ef=EXTRA.get(e,());assert B.R.C.sigma(A,e)%prod(ef)==0 and all(B.O.owner_registry()(q) for q in ef);h=(*h,*ef)
    if p is not None:
        assert B.R.C.valuation(B.E.state(r)[2],B.P)==1 and p in B.E.split(r,B.P)
        r[B.P]=p;s.extend((B.P,p))
        ph=(*B.F.get(p,()),*{6:B.P6,8:B.P8}.get(p,()))
        assert all(B.O.owner_registry()(a) and B.R.C.sigma(B.P,p)%a==0 for a in ph);h=(*h,*ph)
    q=max(f,default=None)
    if qe is not None:
        assert q and B.R.C.valuation(B.E.state(r)[2],q)==1 and qe in B.E.split(r,q)
        r[q]=qe;s.extend((q,qe));qf=QF.get((e,qe),())
        assert B.R.C.sigma(q,qe)%prod(qf)==0 and all(B.O.owner_registry()(a) for a in qf)
        if qf and qe in (1,2):assert prod(qf)*(2 if qe%2 else 1)==B.R.C.sigma(q,qe)
        h=(*h,*qf)
    x,o,d=B.E.state(r);n=known(r,d,h);z=dict(scope=s,closed=True)
    if abund(r,d,n)>2:return dict(z,why='abundance')
    fixed=any(v%2 for v in r.values())
    if not fixed:
        y=reserve(r,n)
        if y['closed']:return dict(scope=s,why='reserve',**y)
    mapping={'T':T,'S':S,'A':A,'P':B.P,'Q':q};ts=tuple(mapping[k] for k in keys);z.update(closed=False,targets=ts)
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
    p=ArgumentParser(description=__doc__);p.add_argument('case',nargs='+');p.add_argument('--seconds',type=int,default=75);p.add_argument('--worker',action='store_true');a=p.parse_args()
    for c in a.case:
        if a.worker:
            e,*ks=c.split(':');args=ks[:1]+[int(x) if x else None for x in ks[1:]];print(json.dumps(run(int(e),*args),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,c,'--worker'],timeout=a.seconds)
                if z.returncode:print('OPEN guard',c,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',c,flush=True)
