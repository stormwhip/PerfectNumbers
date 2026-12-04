"""Authenticated exact paid/CRT geometry at the remaining x4 sextic heights."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticGrid import Q,H,FIXED,T,registry,split,sigma,problem
from X4Parity import blocks
from X24Deep import discount_gate
from BigPrime import PrimeRegistry
from PriceMitm import small_rows
from Carrier import scan
from X4GeometryFast import geometry,D
from X8Abundance import classes
from X4GridPrice import run as priced
import X4GridPrice as G,X4DeepPaid as L,X8Abundance as A

N={4:(418810164654131521,),8:(19,1951,23059,34552981,331711,17902785996181),
10:(397,1013,7151,39468506723628131348960625609466591),12:(443,389845691,425325118447741970303318057109896142933097),
14:(31,1951,331711,54863115913591,418810164654131521,103119558973732274521),
16:(1427627,21547797446663622614918109444533420433109621837806483359489696003),
18:(191,38039,4909601,7636454808636839416505296273847,73083151151383729971944642976521647),
24:(101,1301,4451,418810164654131521,22026446657877472065280494342729677466696232867104313136650230334446181922019251),
26:(19,1951,23059,95527,196453,331711,34552981,141491773,17902785996181,7496950489703370842619480160065815424610645261456985169513607),
28:(1973,12413,923849234699,2805885167190169,35591248590519738221138690159948264077396049636879396575537571601239899568488790818270139),
30:(373,14461501,271079033209560926851993653100699123318243049335722221631641926351555614403709203312065357820785999249954961901810811524737),32:(331,397,1013,1951,7151,331711,39468506723628131348960625609466591),36:(223,2591),
38:(443,1951,331711,225733,389845691,425325118447741970303318057109896142933097),40:(83,),42:(2449920991283,1025973861064765331)}


def run(e,mode='fast'):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'OnlySexticGeometryPacketReceipt.json').read_bytes())['x4'];assert e in p0['sextic_remaining']
    chains={str(z[0][0]):z for line in (d/'X4SexticMidChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(line)),list)};R=PrimeRegistry(chains)
    base=registry()
    def ck(q):return R(q) if str(q) in chains else base(q)
    p,_,B,s,c=problem(4);_,s,c=next(v for v in split(B,s,c,p) if v[0]==6);_,s,c=next(v for v in split(B,s,c,Q) if v[0]==e)
    sc=[2,6,2,719850697,4,p,6];assert p0['scope']==sc and p0['sextic_owner']==Q
    f=N.get(e,H.get(e,()));assert sigma(Q,e)%prod(f)==0 and all(ck(q) for q in f)
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(f);n={q:T.R.C.valuation(c.d,q) for q in b if c.d%q==0};assert all(ck(q) for q in n)
    ban={5,7};old=(D.registry,D.small_rows,L.cert,A.split,G.cert,G.small_rows,G.branch)
    D.registry,D.small_rows,L.cert,A.split,G.cert,G.small_rows= lambda:ck,small_rows,ck,L.split,ck,small_rows
    try:
        if any(c.d%q==0 for q in ban):return dict(scope=sc+[Q,e],closed=True,reason='prior forbidden owner',new_original_exclusions=[])
        a=classes(B,s,c,tuple(sorted(n)),ban)
        if not a:return dict(scope=sc+[Q,e],closed=True,reason='no local Euler placement',new_original_exclusions=[])
        if e in (14,24,32,40):
            from X8Abundance import ratio
            ban|={q for q in (17,23,29) if q not in n and q not in dict(s.exact) and all(v*ratio(q,1 if q%4==1 else 2)>2 for v,_ in a.values())}
        if mode=='price':
            G.branch=lambda *_:(sc+[Q,e],B,s,c,b,ban)
            return dict(priced(0,0),new_original_exclusions=[])
        t=blocks(s,c,n);assert t
        rows=dict(s.exact);ts=tuple(q for q,k in s.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k);g=discount_gate(B,rows,c,n)
        try:z,V=geometry(B,rows,c,ts,n,t,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%s for s in ban))
        except (NotImplementedError,AssertionError):return dict(scope=sc+[Q,e],closed=False,reason='geometry guard',new_original_exclusions=[])
    finally:D.registry,D.small_rows,L.cert,A.split,G.cert,G.small_rows,G.branch=old
    h=z['counts'];no_roles=not(z['interior'] or h['named_placement'] or h['ordinary_placement'][0]);cs=[]
    if no_roles and mode=='carrier':
        for j,(k,Z) in enumerate(t):
            if z['merged'][j]:cs.append(scan(ts,k,Z,V[j+1],z['merged'][j],1000001,128,1000000000000,z['geometry_order_pairs'][j],False,True,True))
        assert bool(cs)==bool(any(h['ordinary_placement'][1:]))
    elif any(h['ordinary_placement'][1:]):no_roles=False
    good=no_roles and all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in cs)
    return dict(scope=sc+[Q,e],closed=good,geometry=h,carrier=cs,bans=sorted(ban),floors=[z['raw_floor'],z['nonlin_floor']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int);p.add_argument('--mode',choices=('fast','carrier','price'),default='fast');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height,a.mode)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4SexticMid{a.height}{a.mode.title()}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
