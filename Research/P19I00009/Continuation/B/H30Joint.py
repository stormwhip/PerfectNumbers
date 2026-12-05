"""Local exact secondary h30 price and progressively factored owner states."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H32Joint as B
from Scope import registry,seed
from Roles import T,S,known
from Mixed60 import abund
from PaidBank import cost
from PrimeFilter import accepts
from Low70 import prepare,reserve
from H72V12 import FACT as P12
from Part32Q4G6 import PI

PMORE={10:(23,5171,4872809107,PI),12:P12}
P1=(3,5,28476955709)
JF={(1,2):(19,373,114425992166053993),(1,4):(11,2706355961,22090046808785691620275318741711),
     (2,2):(3,7,21621577,3531409562053),
    (2,4):(31,41,32251,954221,33306941,1973499616798736848621),
    (2,6):(29,36541,52067,306377,243874902800824132301969276300415559788605636651),
    (2,10):(661,124869779,128414760886234170075456678280194241559474342143077392015461390439284289597443602498211561095679),
    (4,2):(1129,1597,63455983,1639195603,39565995230143,764129755702923013),
    (4,4):(5,6430027599768624444153404299331874080354516331176601749575983767614172164813555586421586749982821490107609521)}

A=8991439855519813
Q={1:83052593297,2:118076678339267794418113,4:6846658256943605268910752605155236703042947821,6:158899698778857067621676922785528163342353,
   8:28087763137534544477882536883323,10:307377410468558124900600533507730383359061336521009981320073333689460627136593959349952314661021160347371294013371118529854267173,14:6846658256943605268910752605155236703042947821}
QF={(2,1):(1181,12893,3877307555099929),
    (2,2):(3,7,73,562399,16171174370168783002492520365462719649),
    (2,4):(9901,149201579081,79527111443518275881,58945136088105713286101,28069898755051503476359925088634981),
    (2,5):(1181,12893,3877307555099929,3,7,73,562399,16171174370168783002492520365462719649,13,9787,15307,7158882459440652357855286115387168221),
    (2,6):(29,22709), (2,10):(23,947,11903,3553243), (2,12):(53,677,3797),
    (4,1):(3,11,11,23,50107369531,953169337376449,8585044033116281),
    (4,2):(589838238043,805680168225887887,1083600478280506676989,91031671441989509719077387502663874723287),
    (4,4):(5,31,1801,283001,2313541,150343236785000923590750221,79968716723087738305183734443770891898929676931243508700666428051170266548345785802103692202498287406779350195312404876059306290030168811751), (6,4):(140681,297267818021,127034062180811,10080077418380702581,11904876657043575008149507345945617044505842016298607342091856875282764307129534813239922379577524908055254109957631),
    (6,1):(3,3,71,24509,1776791,32345129,88271680570661717293),
    (6,2):(31,203641,141847332584509,28196685455649753706285149910784030693127829760974274078133817),
    (8,2):(3,7,79,475540951217748280971186136451927703830546481018110522635567), (8,4):(71,10374510907571,3250522242935491,5702943468430848331),
    (10,1):(13,32693,1976069,475443491), (10,2):(3,820681)}
QFULL={(2,1),(2,2),(2,4),(2,5),(4,1),(4,2),(4,4),(6,1),(6,2),(6,4),(8,2)}
LF={(2,4,1,2):(3,2053,2788298440585000535168421820270670832373),
    (4,1,2,2):(3,31,6607,11855989,10965098527),
    (4,1,2,6):(967,26713,4210911021564665097569225659,4685840928818071649792609719039213),
    (6,1,2,2):(3,37,149251,2723113,253943941,1220011404976999554255811),
    (4,2,2,2):(3,13,19,54409,138703724513791,442444156141074309048658137487)}
KF={(2,1,2):(3,5011171292278330945214910301657),
    (2,1,4):(11,61981,344626290324581,961880978318415443496946958311949235820271),
    (2,1,6):(43,8821,816106283722000794209,10976111470941467867745240739359818569557063879105313059403489198793),
    (2,1,8):(3,3,5011171292278330945214910301657,1279,21264031,7471786745827,5573392699554631251897960884632345930769802867971991540968645015761219),
    (2,1,10):(89,1902950858843,472857469087499,18854317556960051),
    (2,2,1):(5,5,323423487403375660049850407309254393),
    (2,2,2):(3,3907,36979,603341628959565464691626561373374479801125588114734411479785599689),
    (2,4,1):(353,449,21368059,4144047549867522731017),
    (2,4,2):(3,7,13,2886150974794292837944724977885764912362836008623883836223204928591),
    (4,1,2):(13,73,223,1597,1597,7159,67489,282630346351),
    (4,1,4):(5,11,41,331,2381), (4,1,6):(120807079,368210228401),
    (4,2,2):(3,7,541,3177949,4723879,428946656819647597,2277202906422421275997,49741373031671196647072083),
    (6,1,2):(3,19944361,1101533197,118223501734883732999593),
    (6,1,4):(31,101,11239331,5861174005169353836782973464051,294359079570314976719760792494180067391), (6,1,6):(949015088113,),
    (6,2,2):(3,31,751,260889908782095090770114617,43633088284800169417738515579520056423220116094914711022585367509990462520873011205334207697)}
KFULL={(2,1,2),(2,1,4),(2,1,6),(2,1,8),(2,2,1),(2,2,2),(2,4,1),(2,4,2),(4,1,2),(4,2,2),(6,1,2),(6,1,4),(6,2,2)}
ROOT=(1861,3163,4093,12277,1052148991,A)
F={1:(7,11,19,37,83052593297),2:(3,13,43,408283,118076678339267794418113),
   4:(954637132890796321,6846658256943605268910752605155236703042947821),
   5:(3,7,11,13,19,37,43,22303,408283,920011,43380549139,83052593297,90825362011,118076678339267794418113),
   6:(113,547,5573,51059,52943507,4602335207,775951035896259190594747,158899698778857067621676922785528163342353),
   8:(3,3,13,43,408283,118076678339267794418113,73964881544782843,45232892121512879324173,1874377791689011020736777,28087763137534544477882536883323),
   9:(7,11,19,37,431,12975211,83052593297,49859973511,4121637806203046772931,5687264240483994907841,954637132890796321,6846658256943605268910752605155236703042947821),
   10:(1321,2333,3645884716094379206917327,Q[10])}


def setup():
    prepare(2);old=B.O.owner_registry();new=registry((HERE/'H30EarlyPrime.json',HERE/'H30LowPrimes.json',HERE/'H30ChildPrimes.json',HERE/'H30A2Q2Prime.json',HERE/'H30A9Primes.json',HERE/'H30MediumPrimes.json',HERE/'H30A10Primes.json',HERE/'H30A8Q2Prime.json',HERE/'H32P10Prime.json',HERE/'H30TertiaryPrime.json',HERE/'H30A4Q2K2Primes.json',HERE/'H30A6Q4AndNestedPrimes.json',HERE/'H30A1JPrimes.json',HERE/'H30A1P4J2Primes.json',HERE/'H30A6K4Primes.json',HERE/'H30A2Q45Primes.json',HERE/'H30A4Q4Primes.json',HERE/'H30A4L6Primes.json',HERE/'H30A2KPrimes.json',HERE/'H30A6FinalAndP2Primes.json',HERE/'H30A1J10Prime.json',HERE/'H30A2Q1LowPrimes.json',HERE/'H30DeepLowPrimes.json'));B.O.owner_registry=lambda:lambda p:new(p) or old(p)
    r=seed(30);d=B.E.state(r)[2]
    assert B.R.C.sigma(S,30)%prod(ROOT)==0 and all(B.O.owner_registry()(p) for p in (*B.BASE,*ROOT))
    assert B.R.C.valuation(d,A)==1
    return r


PART={8:(3,3,13,43,408283,118076678339267794418113),9:(7,11,19,37,431,12975211,83052593297),
      10:(1321,2333),12:(53,),13:(7,11,19,37,281,743,7547,68699,235369,860957399,83052593297,
                      113,547,5573,51059,52943507,4602335207,775951035896259190594747,158899698778857067621676922785528163342353,
                      327873643908763,35126349115326299839,298804460927272141782426334101527),
      14:(3,13,43,408283,118076678339267794418113,954637132890796321,6846658256943605268910752605155236703042947821,61,541,15739442941,434081095621),
      16:(307,27541,55897,26822840041)}


IF={(4,2,2):(3,4651,10041402409,4167467843241083513479),
    (4,2,4):(3881,82421,126541,47530591843693249718534823731,177207639430428802668190835671),
    (4,2,6):(631,31081,3292031,179314337288580196403,17194889770300108031184538567837542686435597148325648296066301674942954841),
    (2,4,2):(3,7,92564779610839,2003590789724758156981804477),
    (2,4,4):(5,573851,455702047968679661,11601070289622808976739392836231086351285379993968110911084231),
    (2,6,2):(67,1567,3522360943,160826111864608800842452315536807187081883703445182862910618643433993501993696039)}


def run(e,keys='TSA',p=None,qe=None,je=None,ke=None,le=None,ie=None):
    r=setup();assert e in B.E.split(r,A);r[A]=e
    f=F.get(e,());h=(*ROOT,*B.BASE,*f);s=[12,30,A,e]
    if f:assert prod(f)*(2 if e%2 else 1)==B.R.C.sigma(A,e) and all(B.O.owner_registry()(q) for q in f)
    pf=PART.get(e,());assert B.R.C.sigma(A,e)%prod(pf)==0 and all(B.O.owner_registry()(q) for q in pf);h=(*h,*pf)
    if p is not None:
        assert B.R.C.valuation(B.E.state(r)[2],B.P)==1 and p in B.E.split(r,B.P)
        r[B.P]=p;s.extend((B.P,p))
        peels=({**PMORE,1:P1} if e==12 else PMORE)
        ph=peels.get(p,(*B.F.get(p,()),*{6:B.P6,8:B.P8}.get(p,())))
        assert all(B.O.owner_registry()(a) and B.R.C.sigma(B.P,p)%a==0 for a in ph);h=(*h,*ph)
        if p in peels:assert prod(ph)*(2 if p%2 else 1)==B.R.C.sigma(B.P,p)
    j=None
    if je is not None:
        assert p in (1,2,4,6,8);j=max(ph)
        assert B.R.C.valuation(B.E.state(r)[2],j)==1 and je in B.E.split(r,j)
        r[j]=je;s.extend((j,je));jf=JF.get((p,je),())
        if jf:assert prod(jf)==B.R.C.sigma(j,je) and all(B.O.owner_registry()(a) for a in jf)
        h=(*h,*jf)
    i=None
    if ie is not None:
        assert e==1 and (p,je) in ((4,2),(2,4),(2,6));i=max(jf)
        assert B.R.C.valuation(B.E.state(r)[2],i)==1 and ie in B.E.split(r,i)
        r[i]=ie;s.extend((i,ie));io=IF.get((p,je,ie),())
        if io:assert prod(io)==B.R.C.sigma(i,ie) and all(B.O.owner_registry()(a) for a in io)
        h=(*h,*io)
    q=Q.get(e)
    if qe is not None:
        assert q and B.R.C.valuation(B.E.state(r)[2],q)==1 and qe in B.E.split(r,q)
        r[q]=qe;s.extend((q,qe));qf=QF.get((e,qe),())
        assert B.R.C.sigma(q,qe)%prod(qf)==0 and all(B.O.owner_registry()(a) for a in qf)
        if (e,qe) in QFULL:assert prod(qf)*(2 if qe%2 else 1)==B.R.C.sigma(q,qe)
        h=(*h,*qf)
    k=None
    if ke is not None:
        assert (e,qe) in ((2,1),(2,2),(2,4),(4,1),(4,2),(6,1),(6,2),(8,4));k=max(qf)
        assert B.R.C.valuation(B.E.state(r)[2],k)==1 and ke in B.E.split(r,k)
        r[k]=ke;s.extend((k,ke));tag=e,qe,ke;kf=KF.get(tag,())
        assert B.R.C.sigma(k,ke)%prod(kf)==0 and all(B.O.owner_registry()(a) for a in kf)
        if tag in KFULL:assert prod(kf)*(2 if ke%2 else 1)==B.R.C.sigma(k,ke)
        h=(*h,*kf)
    l=None
    if le is not None:
        assert tag in KFULL;l=max(kf)
        assert B.R.C.valuation(B.E.state(r)[2],l)==1 and le in B.E.split(r,l)
        r[l]=le;s.extend((l,le));lf=LF.get((*tag,le),())
        if lf:assert prod(lf)==B.R.C.sigma(l,le) and all(B.O.owner_registry()(a) for a in lf)
        h=(*h,*lf)
    x,o,d=B.E.state(r);n=known(r,d,h);z=dict(scope=s,closed=True)
    if abund(r,d,n)>2:return dict(z,why='abundance')
    fixed=any(v%2 for v in r.values())
    if not fixed:
        y=reserve(r,n)
        if y['closed']:return dict(scope=s,why='reserve',**y)
    mapping={'T':T,'S':S,'A':A,'P':B.P,'Q':q,'J':j,'K':k,'L':l,'I':i};ts=tuple(mapping[k] for k in keys);z.update(closed=False,targets=ts)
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
    p=ArgumentParser(description=__doc__);p.add_argument('case',nargs='+');p.add_argument('--seconds',type=int,default=90);p.add_argument('--worker',action='store_true');a=p.parse_args()
    for c in a.case:
        if a.worker:
            e,*ks=c.split(':');args=ks[:1]+[int(x) if x else None for x in ks[1:]];print(json.dumps(run(int(e),*args),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,c,'--worker'],timeout=a.seconds)
                if z.returncode:print('OPEN guard',c,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',c,flush=True)
