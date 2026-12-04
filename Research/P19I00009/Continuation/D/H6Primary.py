"""Bounded three-target sweep of the largest authenticated (18,6) owner."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from functools import cache
from math import gcd,prod
from LowF18 import exponents,init,prime as stock_prime,scope,sigma,T,S
import Axis,Multi,Scope
from Multi import mixed
from Axis import exact

EV={4051399901325325820640551937927989723302982337546761:(3348596473472845092604681404707896422209626027,),
    3348596473472845092604681404707896422209626027:(241365358186157453,549399088419292266401),
    549399088419292266401:(74843,242647,5402239),83072066499579133396151:(6034919922617,),
    18541317830942023710059413:(28123,23281677061),
    860337335949350011566923770580707327:(849282473119,1257083594536631),
    7093837680099029055673664575867519657162339966723986608888761:(1371565313269056347673658038775792612391162326215467,),
    1371565313269056347673658038775792612391162326215467:(210467670810665981,16290623915000329426981609),
    16290623915000329426981609:(38561548669849,),
    6401434747821780008690191631:(1180560298877018722199,),
    1180560298877018722199:(44026322191,),
    2664671859435899777009178352875973941796840194058091:(266467185943589977700917835287597394179684019405809,),
    266467185943589977700917835287597394179684019405809:(14943506543627003,25224784560708957118804033),
    25224784560708957118804033:(335942099272523,),
    6844258632041870680202389259079906911463513305231616122055358603550558660209209923050095944779:(971531500710636430613927219538691809553348374148721403109,),
    971531500710636430613927219538691809553348374148721403109:(454598583983695676401844024517448039,),
    454598583983695676401844024517448039:(7170098482440548821832813231719,),
    7170098482440548821832813231719:(9074823493,725500547,)}

@cache
def prime(p):
    if p not in EV:return stock_prime(p)
    fs=EV[p];F=prod(fs)
    assert F*F>p and (p-1)%F==0 and len(set(fs))==len(fs) and all(q<p and prime(q) for q in fs)
    return all(any(pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1 for a in range(2,32)) for q in fs)

P=1349274194381
AXIS=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36,37,38]
INDEX={2:(8019079,),3:(1606552833817814419,),5:(105904424981,6849660511321,83072066499579133396151),6:(1511947,2556483263562913),7:(1247527,170548607945003,4051399901325325820640551937927989723302982337546761),9:(44119,6549001993),11:(131759,),13:(647594611,),21:(211,),23:(292147,),27:(9397,438049),31:(225061,),33:(6073,)}

def hints_for(e):
    return tuple(sorted({p for d,ps in INDEX.items() if (e+1)%d==0 for p in ps}))

def run(es=(),cap=500,*,pair_only=False,stock_hints=False):
    assert __debug__; init();rows=scope(6)
    Axis.prime=Multi.prime=prime
    Scope.O.owner_registry=lambda:prime
    for e0 in (1,2,4,5,6):
        pset=set(hints_for(e0))|{2,3,5,7,11,13,29,61,157,967,1429}
        n=sigma(P,e0)
        for p in pset:
            assert prime(p)
            while n%p==0:n//=p
        assert n==1
    assert exponents(rows,P)==(1,78,AXIS)
    es=list(es or AXIS); assert len(set(es))==len(es) and set(es)<=set(AXIS)
    for e in es:
        hints=() if stock_hints else hints_for(e)
        assert all(prime(q) and sigma(P,e)%q==0 for q in hints)
        out=exact(6,((P,e),),hints)
        assert out['scope']==[18,6,P,e]
        if not out['closed'] and not pair_only:
            x=mixed(6,rows|{P:e},hints,lim=cap,receivers=(T,S,P))
            assert x['scope']==out['scope']; out=x
        yield out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--trial-cap',type=int,default=500);ap.add_argument('--check-high',action='store_true');ap.add_argument('--pair-only',action='store_true');ap.add_argument('--stock-hints',action='store_true');a=ap.parse_args()
    high=[22,24,26,28,30,32,34,36,38]
    if a.check_high:assert not a.e and a.trial_cap==500 and not (a.pair_only or a.stock_hints)
    cut=[]
    for z in run(high if a.check_high else a.e,a.trial_cap,pair_only=a.pair_only,stock_hints=a.stock_hints):
        if z['closed']:cut.append(z['scope'][-1])
        print(json.dumps(z,sort_keys=True),flush=True)
    if a.check_high:assert cut==high
    remaining=sorted(set(AXIS)-set(cut))
    print(json.dumps(dict(scope=[18,6],owner=P,axis=AXIS,tail=78,cut=cut,remaining=remaining,closed=not remaining),sort_keys=True))
