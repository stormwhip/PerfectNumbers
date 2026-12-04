"""Authenticated h32 second-owner and joint-price disjoint supply roles."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,subprocess,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import E,O,R,BASE,seed,registry
from Roles import T,S,known,part
from Low70 import prepare,F
from H72V6 import FACT as P6
from H72V8 import FACT as P8
from Mixed60 import abund
from H72V2High import reserve
from PrimeFilter import accepts
from TightBank import cost
from PaidBank import cost as paid_cost
import Carrier as C

HERE=Path(__file__).resolve().parent
P=BASE[1]
G=39165545768153953831
H=9851829759579669240583
J=18790981001907367266471909744394957742198041235371172663529999971
Q=1533581097468486062252155831669
V=829663883279532668722402777
W=2813260046548592054157355597
U=188612356267930018001
Z=41385469754873311344668244979
X6=1571724295124035646227452893420569
S3=(3,7,7,829,138739)
S11=(23,G,Q)
S33=(67,3376678933)
QH=[1,2,4,5,6,8,9,10,12,13,14,16,17,18]
QF={1:(5,434827,46826536721,7531790042701),2:(3,19,397,188707,126436024459,5250336082939,V)}
VF={1:(29,149,509,188612356267930018001),2:(3,7,7,73,17791,1281604243678043611,2813260046548592054157355597)}
QPEEL={4:(61,244381,5115661,2729365201,495540051491),6:(2311,8191,308491,520633,1584311)}
R6=1795595542821497048492743193729994935852590417302940456293105587840269197286356069629641624252263913225207434781006726659044939
VPEEL={4:(11,541,207521,4939958531037041),6:(2764039937,65714359145923941886146589,R6),8:(3,7,19,73,17791)}
GPEEL={6:(2129,2423,8535269),8:(3,7,619,1567,3547,93601,500167),12:(709307,),16:(103,307)}
WPEEL={6:(642223,),8:(3,4663,187651)}


def setup():
    prepare(2);old=O.owner_registry()
    g=registry((HERE/'H32SecondPrimes.json',HERE/'H32Q2Prime.json',HERE/'H32VLowPrimes.json',HERE/'H32U2Prime.json',HERE/'H32W2Prime.json',HERE/'H32G2Prime.json',HERE/'H32LowerPrimes.json',HERE/'H32W4Z6Primes.json',HERE/'H32H2Prime.json',HERE/'H32X2Prime.json',HERE/'H32H4Prime.json',HERE/'H32J2Prime.json',HERE/'H32V6Primes.json'));auth=lambda p:g(p) or old(p);O.owner_registry=lambda:auth
    r=seed(32);_,_,d=E.state(r)
    assert prod(S3)==part(S,3) and prod(S11)==part(S,11) and part(S,33)%prod(S33)==0
    assert all(auth(p) for p in (*S3,*S11,*S33,*BASE)) and R.C.valuation(d,Q)==1 and E.split(r,Q)==QH
    return r


def run(q,p=None,v=None,w=None,fifth=None,sixth=None,mode='both',g=None,paid=False,hh=None,jj=None):
    r=setup();assert q in QH;r[Q]=q;scope=[12,32,Q,q];h=(*S3,*S11,*S33,*BASE)
    if q in QF:
        f=QF[q];assert prod(f)*(2 if q==1 else 1)==R.C.sigma(Q,q) and all(O.owner_registry()(p) for p in f)
        h=(*h,*f)
    f=QPEEL.get(q,());assert R.C.sigma(Q,q)%prod(f)==0 and all(O.owner_registry()(a) for a in f);h=(*h,*f)
    if p not in (None,0):
        assert p in E.split(r,P);r[P]=p;scope.extend((P,p))
        f=(*F.get(p,()),*{6:P6,8:P8}.get(p,()));assert all(O.owner_registry()(a) and R.C.sigma(P,p)%a==0 for a in f)
        h=(*h,*f)
    if v is not None:
        assert q==2 and v in E.split(r,V);r[V]=v;scope.extend((V,v))
        if v in VF:
            f=VF[v];assert prod(f)*(2 if v==1 else 1)==R.C.sigma(V,v) and all(O.owner_registry()(p) for p in f)
            h=(*h,*f)
        f=VPEEL.get(v,());assert R.C.sigma(V,v)%prod(f)==0 and all(O.owner_registry()(a) for a in f);h=(*h,*f)
        if v==6:assert prod(f)==R.C.sigma(V,6)
    u=None
    if w is not None:
        assert q==2 and v in (1,2)
        u=W if v==2 else U
        assert R.C.valuation(E.state(r)[2],u)>0 and w in E.split(r,u)
        r[u]=w;scope.extend((u,w))
        wf={(1,2):(7,7,726012672182460407113411175801716613347),
            (2,1):(7,23,17029,155921,503453,6535838567),
            (2,2):(3,31755463,2007391883809229497,41385469754873311344668244979)}
        if (v,w) in wf:
            f=wf[v,w]
            assert prod(f)*(2 if w==1 else 1)==R.C.sigma(u,w) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
        if v==2 and w==4:
            a=R.C.sigma(W,4);assert O.owner_registry()(a);h=(*h,a)
        if v==2:
            f=WPEEL.get(w,());assert R.C.sigma(W,w)%prod(f)==0 and all(O.owner_registry()(a) for a in f);h=(*h,*f)
    if g is not None:
        assert R.C.valuation(E.state(r)[2],G)>0 and g in E.split(r,G)
        r[G]=g;scope.extend((G,g))
        if g==2:
            f=(3,7,619,2389921,5011849,9851829759579669240583)
            assert prod(f)==R.C.sigma(G,g) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
        f=GPEEL.get(g,());assert R.C.sigma(G,g)%prod(f)==0 and all(O.owner_registry()(a) for a in f);h=(*h,*f)
    if hh is not None:
        assert g==2 and R.C.valuation(E.state(r)[2],H)==1 and hh in E.split(r,H)
        r[H]=hh;scope.extend((H,hh))
        if hh==2:
            f=(3,13,2467,543259,1856919644946798107358796792755919)
            assert prod(f)==R.C.sigma(H,hh) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
        if hh==4:
            f=(8231,156558911,389034169171,18790981001907367266471909744394957742198041235371172663529999971)
            assert prod(f)==R.C.sigma(H,hh) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
    if jj is not None:
        assert q==4 and g==2 and hh==4 and R.C.valuation(E.state(r)[2],J)==1 and E.split(r,J)==[2,4]
        assert jj in (2,4);r[J]=jj;scope.extend((J,jj))
        if jj==2:
            f=(4519,11119,4505549137,14484409732579,107681799211289472402336693540999642177192834236006333389469259918789365090738458467455592765365671)
            assert prod(f)==R.C.sigma(J,jj) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
    if fifth is not None:
        assert (q,v,w)==(2,2,2) and R.C.valuation(E.state(r)[2],Z)==1 and E.split(r,Z)==list(range(2,15,2))
        assert fifth in E.split(r,Z);r[Z]=fifth;scope.extend((Z,fifth))
        if fifth==2:
            f=(3,67,5449,21589,46086531087169,1571724295124035646227452893420569)
            assert prod(f)==R.C.sigma(Z,fifth) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
        if fifth==6:
            a=R.C.sigma(Z,6);assert O.owner_registry()(a);h=(*h,a)
    if sixth is not None:
        assert (q,v,w,fifth)==(2,2,2,2) and R.C.valuation(E.state(r)[2],X6)==1 and E.split(r,X6)==[1,2,4,5,6,8,9,10,12]
        assert sixth in E.split(r,X6);r[X6]=sixth;scope.extend((X6,sixth))
        if sixth in (1,2):
            f=(5,7,37,61,3877,15907,687923,234489205591819) if sixth==1 else (3,31,10152810277,21355685872513,3832976540116431619,31961991251361477887593)
            assert prod(f)*(2 if sixth==1 else 1)==R.C.sigma(X6,sixth) and all(O.owner_registry()(a) for a in f);h=(*h,*f)
    x,out,d=E.state(r);names=known(r,d,h);z=dict(scope=scope,closed=False)
    if abund(r,d,names)>2:return dict(z,closed=True,why='abundance')
    fix=any(e%2 for e in r.values())
    if not fix:
        rs=reserve(r,names)
        if rs['closed']:return dict(z,why='reserve',**rs)
    ts=tuple(t for t in (T,S,*({'both':(P,Q,V,u,G,Z,H,X6,J),'giant':(Q,V,u,G,Z,H,X6,J),
                                               'latest':(next(t for t in (J,X6,H,Z,G,u,V,Q) if t in r),),
                                               'primary':(P,),'pair':()}[mode])) if t in r and r[t]>R.C.valuation(out,t));z['targets']=ts
    prev=(C.V.cost,C.V.fermat)
    try:
        C.V.fermat=accepts;tmp=(paid_cost if paid else cost)(r,ts,names,details=True)
        if tmp is None:return dict(z,guard='owner_options')
        raw,worst,_,_,_=tmp;z['floor']=len(str(int(raw/worst)))-1
        if fix:return dict(z,closed=raw>R.B,why='fixed_euler')
        if raw<=R.B*worst:return dict(z,guard='nonlinear')
        def memo(a,b,c=(),*,details=False):
            assert a==r and b==ts and set(c)==set(names) and details
            return tmp
        C.V.cost=memo
        dat=C.output(r,ts,names);env,pairs,free,_,cuts=C.project(dat)
        scan=[] if free or dat['named_open'] or dat['interior'] else [C.carrier(dat,j,a) for j,a in enumerate(env)]
        return dict(z,pairs=pairs,qcuts=cuts,free=len(free),named=len(dat['named_open']),interior=len(dat['interior']),
                    carriers=[{k:v for k,v in a.items() if k!='remaining'} for a in scan],
                    closed=not(free or dat['named_open'] or dat['interior'] or any(not a['complete'] or a['open'] for a in scan)))
    finally:C.V.cost,C.V.fermat=prev


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('tests',nargs='+');ap.add_argument('--mode',choices=('both','giant','latest','primary','pair'),default='both');ap.add_argument('--seconds',type=int,default=75);ap.add_argument('--worker',action='store_true');ap.add_argument('--paid',action='store_true');a=ap.parse_args()
    for item in a.tests:
        if a.worker:
            fields=item.split(':');jj=int(fields.pop()[1:]) if fields[-1].startswith('j') else None
            hh=int(fields.pop()[1:]) if fields[-1].startswith('h') else None
            g=int(fields.pop()[1:]) if fields[-1].startswith('g') else None
            print(json.dumps(run(*map(int,fields),mode=a.mode,g=g,paid=a.paid,hh=hh,jj=jj),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,item,'--worker','--mode',a.mode,*(['--paid'] if a.paid else [])],timeout=a.seconds)
                if z.returncode:print('OPEN guard',item,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',item,flush=True)
