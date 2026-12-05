"""Final x8 3389 h2 scope: exact mandatory 24-digit owner heights."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8SexticPaid as P, D2
from X4Parity import blocks
from X24Deep import discount_gate
from Carrier import scan
from BigPrime import PrimeRegistry

U=153531434758538028604889
W=53050197650438318299
F={2:(13,1447,1621,14571783574201786519,W),8:(13,1447,1621,223381,14571783574201786519,W),10:(23,67),12:(53,79,157,4733),16:(29207,)}


def run(selected):
    d=Path(__file__).resolve().parent;fr=json.loads((d/'X8SexticLastThreeReceipt.json').read_bytes());assert 2 in fr['sextic_remaining']
    R=PrimeRegistry({str(U):json.loads((d/'X8GlobalSexticChain.json').read_bytes()),str(W):json.loads((d/'X8FinalSexticSquareChain.json').read_bytes())});assert R(U) and R(W)
    old=(P.cert,P.A.split,D2.small_rows,D2.registry)
    def ck(q):return R(q) if q in (U,W) else old[0](q)
    P.cert,P.A.split,D2.small_rows,D2.registry=ck,P.ls,P.small_rows,lambda:ck
    try:
        (_,sc,B,s,c,b,ban),=P.branches((2,));assert sc==fr['scope']+[fr['sextic_owner'],2] and c.d%U==0 and P.sigma(sc[5],6)%U==0
        b=b|{U};known=tuple(sorted(q for q in b if c.d%q==0));J=P.A.classes(B,s,c,known,ban)
        assert 17 not in known and 17 not in dict(s.exact) and all(v*P.A.ratio(17,1)>2 for v,_ in J.values());ban=ban|{17}
        J=P.A.classes(B,s,c,known,ban);live=sorted({h for _,j in J.values() for h in j[U]});assert set(live)<=F.keys()
        chosen=selected or live;assert set(chosen)<=set(live) and len(set(chosen))==len(chosen);out={}
        for e,t,a in P.ls(B,s,c,U):
            if e not in chosen:continue
            f=F[e];assert P.sigma(U,e)%prod(f)==0 and all(ck(q) for q in f)
            if e==2:assert P.sigma(U,e)==prod(f)
            if any(a.d%q==0 for q in ban):out[e]=dict(closed=True,ban=sorted(q for q in ban if a.d%q==0));continue
            n={q:P.T.R.C.valuation(a.d,q) for q in b|set(f) if a.d%q==0};x=P.A.classes(B,t,a,tuple(sorted(n)),ban)
            if not x:out[e]=dict(closed=True,reason='no local Euler placement');continue
            pre=min(prod(q**(j[q][0]-n[q]) for q in n) for _,j in x.values());pay=a.x*a.d*pre
            if pay>B:out[e]=dict(closed=True,reason='paid support',floor=len(str(pay))-1);continue
            bl=blocks(t,a,n);assert bl
            r=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,r,a,n)
            try:z,V=D2.geometry(B,r,a,ts,n,bl,lambda q,k:g(q,k) and q not in ban and all(P.sigma(q,k)%p for p in ban))
            except (AssertionError,NotImplementedError):out[e]=dict(closed=False,reason='geometry guard');continue
            h=z['counts'];gate=not(z['interior'] or h['named_placement'] or h['ordinary_placement'][0]);cs=[]
            if gate:
                for i,(k,Z) in enumerate(bl):
                    if z['merged'][i]:cs.append(scan(ts,k,Z,V[i+1],z['merged'][i],1000001,128,150000000,z['geometry_order_pairs'][i],False,True,True))
                assert bool(cs)==bool(any(h['ordinary_placement'][1:]))
            good=gate and all(not(v['guarded'] or v['oversize'] or v['divisors']) for v in cs)
            out[e]=dict(closed=good,geometry=h,carrier=cs,floors=[z['raw_floor'],z['nonlin_floor']]);print(e,out[e],flush=True,file=sys.stderr)
        assert set(out)==set(chosen)
        rem=[e for e in live if not out.get(e,{}).get('closed')]
        return dict(scope=sc,owner=U,live=live,results=[dict(out[e],scope=sc+[U,e],height=e) for e in sorted(out)],remaining=rem,closed=not rem,new_original_exclusions=[])
    finally:P.cert,P.A.split,D2.small_rows,D2.registry=old

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',nargs='*',type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height)
    if a.check:assert z==json.loads(Path(__file__).with_name('X8LastOwnerReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
