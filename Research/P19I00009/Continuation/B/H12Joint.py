"""Exact h12 root and optional recipient carrier projections."""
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

A=323382274313407144048000796065811867181823
D=126580744002195484920010253865802472930756403124679257597635949153747
RF=(13,937,3084173,1922507159,A)
Y=133420776969104374021585155592976713753214601651678616580152645573854548249559773904164743070650194337
DF={2:(3,7,97,2671,200461,110107528138857800587363,Y),4:(11,422050166401,232421283126677081),6:(29,29,71,631,1163,12671)}
PS=list(range(2,17,2))
J=15243971160007937332530551
K=7175678922335233012093305636989
L={2:4665547342633129240939655307385727229462656170591,4:241023454219040359538991522666546695856828002157849448036362540776902212502704768301642681360238058689523519017786909316311}
JF={2:(35137998661140892319107,6613315088549458614727082179),4:(5,2511273173396745309791963821,4300594668422808787086862929951689609071252463907081118083152598345749681),6:(29,43,20046223,4497766328257479688993,3903003540880984502235334979,28595247898150371418545399536228494889866324034123376121849738521261331045682775887652684451),8:(19,37,37,433,2179,2269,958051,7296643),10:(23,)}
F={2:(3,367,2161,347234359,D),4:(J,),6:(29,113,237892019,528998443,4487212305143,K),8:(3,3,367,2161,347234359,D,12889,401473),
   10:(23,16369),12:(13,53),14:(3,367,2161,347234359,D,599145301),16:(16831,153749)}


def setup():
    prepare(2);old=B.O.owner_registry();new=registry((HERE/'H12RootPrime.json',HERE/'H12Q2Prime.json',HERE/'H12D2Primes.json',HERE/'H12Q4Prime.json',HERE/'H12LowestPrimes.json',HERE/'H12Q6Prime.json',HERE/'H12KPrimes.json',HERE/'H12L2Primes.json',HERE/'H12JMorePrimes.json',HERE/'H12WLowPrimes.json',HERE/'H12J2NestedPrimes.json',HERE/'H12J6Primes.json',HERE/'H12M2Prime.json',HERE/'H12N4Prime.json',HERE/'H12O2Prime.json',HERE/'H12U1Prime.json',HERE/'H12U2Prime.json'));B.O.owner_registry=lambda:lambda p:new(p) or old(p)
    r=seed(12);x,o,d=B.E.state(r)
    assert prod(RF)==B.R.C.sigma(S,12) and all(B.O.owner_registry()(q) for q in (*RF,*B.BASE))
    assert B.R.C.valuation(d,A)==1 and A%4==3 and B.E.split(r,A)==PS
    return r


N=6613315088549458614727082179


M=8712736468972149200477303700439


O2=815912835806714672801469061739707
U4=10037653355657821842572763958931985250329433939157651508784186166858397447957001


def run(e,keys='TSA',p=None,de=None,ye=None,je=None,ke=None,le=None,we=None,ne=None,me=None,oe=None,ue=None):
    r=setup();assert e in PS;r[A]=e;f=F.get(e,())
    assert all(B.O.owner_registry()(a) for a in f) and B.R.C.sigma(A,e)%prod(f)==0
    if e==2:assert prod(f)==B.R.C.sigma(A,2)
    h=(*RF,*B.BASE,*f);s=[12,12,A,e]
    if p is not None:
        assert B.R.C.valuation(B.E.state(r)[2],B.P)==1 and p in B.E.split(r,B.P)
        r[B.P]=p;s.extend((B.P,p))
        ph=(*B.F.get(p,()),*{6:B.P6,8:B.P8}.get(p,()))
        assert all(B.O.owner_registry()(a) and B.R.C.sigma(B.P,p)%a==0 for a in ph);h=(*h,*ph)
    if de is not None:
        assert B.R.C.valuation(B.E.state(r)[2],D)==1 and de in B.E.split(r,D)
        r[D]=de;s.extend((D,de));df=DF.get(de,())
        assert all(B.O.owner_registry()(x) for x in df) and B.R.C.sigma(D,de)%prod(df)==0
        if de==2:assert B.R.C.sigma(D,de)==prod(df)
        h=(*h,*df)
    if ye is not None:
        assert (e,de)==(2,2) and B.R.C.valuation(B.E.state(r)[2],Y)==1 and ye in B.E.split(r,Y)
        r[Y]=ye;s.extend((Y,ye))
        if ye==1:
            yf=(30269101,304033,29433608557601,45675963787286235306804239,5391902030876695005437747776866606073219982352187)
            assert 2*prod(yf)==B.R.C.sigma(Y,1) and all(B.O.owner_registry()(x) for x in yf);h=(*h,*yf)
    if je is not None:
        assert e==4 and B.R.C.valuation(B.E.state(r)[2],J)==1 and je in B.E.split(r,J)
        r[J]=je;s.extend((J,je))
        jf=JF.get(je,());assert B.R.C.sigma(J,je)%prod(jf)==0 and all(B.O.owner_registry()(x) for x in jf)
        if je in (2,4,6):assert prod(jf)==B.R.C.sigma(J,je)
        h=(*h,*jf)
    if ke is not None:
        assert e==6 and B.R.C.valuation(B.E.state(r)[2],K)==1 and ke in B.E.split(r,K)
        r[K]=ke;s.extend((K,ke))
        kf={1:(3,5,131,173,49211,214467828263165261381),2:(6211,1776895411,L[2]),4:(11,L[4]),6:(7,491,97861,159322846019)}.get(ke,())
        assert B.R.C.sigma(K,ke)%prod(kf)==0 and all(B.O.owner_registry()(x) for x in kf)
        if ke in (1,2,4):assert prod(kf)*(2 if ke==1 else 1)==B.R.C.sigma(K,ke)
        h=(*h,*kf)
    if le is not None:
        l=L[ke];assert B.R.C.valuation(B.E.state(r)[2],l)==1 and le in B.E.split(r,l)
        r[l]=le;s.extend((l,le))
        if (ke,le)==(2,2):
            lf=(3,19,43,193,751269817,2691277573849,45209901359251983001,503403914348595420037503522416416022940382853236867)
            assert prod(lf)==B.R.C.sigma(l,le) and all(B.O.owner_registry()(x) for x in lf);h=(*h,*lf)
        else:
            lf={(2,4):(5,),(4,2):(6493681,)}.get((ke,le),());assert B.R.C.sigma(l,le)%prod(lf)==0 and all(B.O.owner_registry()(x) for x in lf);h=(*h,*lf)
    w=JF[4][-1]
    if we is not None:
        assert (e,je)==(4,4) and B.R.C.valuation(B.E.state(r)[2],w)==1 and we in B.E.split(r,w)
        r[w]=we;s.extend((w,we))
        if we==1:
            wf=(3,37,2622773,45302743,393578061728407,67612221718228983451,6126807642201431249297)
            assert 2*prod(wf)==B.R.C.sigma(w,1) and all(B.O.owner_registry()(a) for a in wf);h=(*h,*wf)
        if we==2:
            wf=(7,31,24889,1752799,36402697);assert B.R.C.sigma(w,2)%prod(wf)==0 and all(B.O.owner_registry()(a) for a in wf);h=(*h,*wf)
    if ne is not None:
        assert (e,je)==(4,2) and B.R.C.valuation(B.E.state(r)[2],N)==1 and ne in B.E.split(r,N)
        r[N]=ne;s.extend((N,ne))
        n2=(3,7,18013,2142739,6193116270937,8712736468972149200477303700439)
        nf={2:n2,4:(11,41,5591,71741,83231,12656863418414431,10037653355657821842572763958931985250329433939157651508784186166858397447957001),6:(29,43,40699,265583861957,22348984227741221),8:(*n2,3,19,127,937,1693,8929,108667297)}.get(ne,())
        assert B.R.C.sigma(N,ne)%prod(nf)==0 and all(B.O.owner_registry()(a) for a in nf)
        if ne in (2,4):assert prod(nf)==B.R.C.sigma(N,ne)
        h=(*h,*nf)
    if me is not None:
        assert (e,je,ne)==(4,2,2) and B.R.C.valuation(B.E.state(r)[2],M)==1 and me in B.E.split(r,M)
        r[M]=me;s.extend((M,me))
        mf={2:(3,13,61632187,6107110423,6338075857,O2),6:(211,1709)}.get(me,())
        assert B.R.C.sigma(M,me)%prod(mf)==0 and all(B.O.owner_registry()(x) for x in mf)
        if me==2:assert prod(mf)==B.R.C.sigma(M,2)
        h=(*h,*mf)
    if oe is not None:
        assert (e,je,ne,me)==(4,2,2,2) and B.R.C.valuation(B.E.state(r)[2],O2)==1 and oe in B.E.split(r,O2)
        r[O2]=oe;s.extend((O2,oe))
        if oe==2:
            of=(3,1343416431802519,165179299551700549905185001949896342606562139154001)
            assert prod(of)==B.R.C.sigma(O2,2) and all(B.O.owner_registry()(x) for x in of);h=(*h,*of)
    if ue is not None:
        assert (e,je,ne)==(4,2,4) and B.R.C.valuation(B.E.state(r)[2],U4)==1 and ue in B.E.split(r,U4)
        r[U4]=ue;s.extend((U4,ue))
        uf={1:(11,19,436871,54967083588292674937814156843075764409895351714674926971611298168669859),2:(3,229,1403297191,104510035214393290065748312015350466889648366704346509142180522694319441604105621154746169649241274000410708943580599512116425574330495631650994659)}.get(ue,())
        if uf:assert prod(uf)*(2 if ue==1 else 1)==B.R.C.sigma(U4,ue) and all(B.O.owner_registry()(x) for x in uf)
        h=(*h,*uf)
    x,o,d=B.E.state(r);n=known(r,d,h);z=dict(scope=s,closed=True)
    if abund(r,d,n)>2:return dict(z,why='abundance')
    fixed=any(v%2 for v in r.values())
    if not fixed:
        y=reserve(r,n)
        if y['closed']:return dict(z,why='reserve',mass_floor=y['mass_floor'])
    mapping={'T':T,'S':S,'A':A,'P':B.P,'D':D,'Y':Y,'J':J,'K':K,'L':L.get(ke),'W':w,'N':N,'M':M,'O':O2,'U':U4};ts=tuple(mapping[k] for k in keys);z.update(closed=False,targets=ts)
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
            e,*ks=c.split(':');args=ks[:1]+[int(x) if x else None for x in ks[1:]];print(json.dumps(run(int(e),*args),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,c,'--worker'],timeout=a.seconds)
                if z.returncode:print('OPEN guard',c,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',c,flush=True)
