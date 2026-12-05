"""h36 prices with authenticated full sigma of the second seed owner."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import subprocess,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import E,O,R,BASE,registry,seed
from Roles import known,T,S
from Mixed60 import abund
from H72V2High import reserve
from TightBank import cost
from PrimeFilter import accepts
import Carrier as C
from Low70 import F,prepare as authenticate
from H72V6 import FACT as P6
from H72V8 import FACT as P8

HERE=Path(__file__).resolve().parent
Q=655168725858014323063595712695297153875789869902654582318247493353279532645177957638934021215469188434568618117338278411733778800977705154461353574093970506808745601
A=(6661,2919565884922261,Q)
J=18953261544467576921705572735927360468488145167120219990936237263384037636782803295702930276366590135495345037203287263747217229295992887745956591316931263399
P=BASE[1]


def setup():
    authenticate(2);stock=O.owner_registry()
    g=registry((HERE/'H36SecondPrime.json',HERE/'H36EulerPrime.json'));auth=lambda p:g(p) or stock(p)
    O.owner_registry=lambda:auth
    r=seed(36);x,o,d=E.state(r)
    assert R.C.sigma(S,36)==prod(A) and all(auth(p) for p in A+BASE)
    assert all(R.C.valuation(d,p)==1 for p in (P,Q))
    assert E.split(r,Q)==[1,2]
    return r


def run(q=None,p=None,target='both'):
    r=setup();sc=[12,36];h=(*A,*BASE)
    if q is not None:
        r[Q]=q;sc.extend((Q,q));assert q in (1,2)
        if q==1:
            fs=(13,13,13,7867,J);assert prod(fs)*2==R.C.sigma(Q,1) and all(O.owner_registry()(a) for a in fs)
            h=(*h,*fs)
    if p is not None:
        assert p in E.split(r,P);r[P]=p;sc.extend((P,p))
        candidates=(*F.get(p,()),*{6:P6,8:P8}.get(p,()))
        for a in candidates:
            assert O.owner_registry()(a) and R.C.sigma(P,p)%a==0
        h=(*h,*candidates)
    _,out,D=E.state(r);n=known(r,D,h)
    z=dict(scope=sc,closed=False)
    if abund(r,D,n)>2:return dict(z,closed=True,why='abundance')
    fixed=any(e%2 for e in r.values())
    if not fixed:
        rs=reserve(r,n)
        if rs['closed']:return dict(z,why='reserve',**{k:v for k,v in rs.items() if k!='closed'},closed=True)
    ts=(T,S,*((P,Q) if target=='both' else (P,) if target=='primary' else (Q,) if target=='giant' else ()))
    ts=tuple(t for t in ts if t in r and r[t]>R.C.valuation(out,t));z['targets']=ts
    vf,vc=C.V.fermat,C.V.cost
    try:
        C.V.fermat=accepts
        result=cost(r,ts,n,details=True)
        if result is None:return dict(z,guard='owner_options')
        raw,worst,_,_,_ = result
        z.update(floor=len(str(int(raw/worst)))-1)
        if fixed:return dict(z,closed=raw>R.B,why='fixed_euler')
        if raw<=R.B*worst:return dict(z,guard='nonlinear')
        def memo(rr,t,o=(),*,details=False):
            assert rr==r and t==ts and set(o)==set(n) and details
            return result
        C.V.cost=memo
        d=C.output(r,ts,n);env,pairs,free,_,cuts=C.project(d)
        scan=[] if free or d['named_open'] or d['interior'] else [C.carrier(d,j,x) for j,x in enumerate(env)]
        return dict(z,free=len(free),named=len(d['named_open']),interior=len(d['interior']),pairs=pairs,qcuts=cuts,
                    carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in scan],
                    closed=not (free or d['named_open'] or d['interior'] or any(not a['complete'] or a['open'] for a in scan)))
    finally:C.V.fermat,C.V.cost=vf,vc


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('p',type=int,nargs='*');a.add_argument('--q',type=int,choices=(1,2));a.add_argument('--target',default='both',choices=('both','giant','primary','pair'));a.add_argument('--seconds',type=int,default=70);a.add_argument('--worker',action='store_true');u=a.parse_args()
    if u.worker:
        print(json.dumps(run(u.q,u.p[0] if u.p else None,u.target),sort_keys=True),flush=True)
    else:
        for p in u.p or [None]:
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,'--worker','--target',u.target]
            if u.q is not None:cmd+=['--q',str(u.q)]
            if p is not None:cmd+=[str(p)]
            try:
                rt=subprocess.run(cmd,timeout=u.seconds)
                if rt.returncode:print('OPEN guard',u.q,p,rt.returncode,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',u.q,p,flush=True)
