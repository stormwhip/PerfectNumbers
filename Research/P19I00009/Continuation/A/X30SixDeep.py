"""Exact compulsory owner chains for the last V6/W2 arm of x30 root h2."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30CommonFactor import P as CF
from X30TwoOwners import A,D,F,FIXED,G,J,L,OUTPUT,T,V,W6,X,blocks,discount_gate,geometry,lower,price,problem,registry,scan,sigma,small_rows
from BigPrime import PrimeRegistry

K=31349415146310182804487019371643;Z=2900602792293555684234586651971027484974736558759;Y=13342376644605723039242587144381934465379322741583845101900392127786301959307716259571279010262809155126264508534553544111
FJ=(3,2938607271795817357,K);FK=(3,112940412779809,Z)
FS={J:{1:(2,2,17,17,834107,995329,17322073039),2:FJ,4:(5,41),5:(2,2,3,17,17,31,457,1171,231643,834107,995329,17322073039,*FJ[1:]),6:(7,71,113,11117,90847),8:(3,3,*FJ[1:]),9:(2,2,5,11,11,17,17,41,834107,995329,17322073039),10:(397,),12:(79,157,10427,22907,144899),14:(3,5,41,13831,*FJ[1:])},K:{1:(2,2,379,8071617727,2561944140206136467),2:FK,4:(11,6581,Y),5:(2,2,3,379,8071617727,2561944140206136467,*FK[1:]),6:(7,29,281),8:(3,3,19,73,*FK[1:]),9:(2,2,11,379,6581,18181,8071617727,2561944140206136467,Y),10:(67,199,4049,23827)},Z:{2:(3,103,8467,2223217,68465989,4941191119,22082567449753,804915207831061,212657365331505229,1131149380286510340493),4:(541,556331),6:(29,2591,787837)}}
NODES=(J,K,Z)
FULL={(J,1),(J,2),(K,1),(K,2),(K,4),(Z,2)}


def run(depth,sel,crt,common):
    d=Path(__file__).resolve().parent;b0=json.loads((d/'X30TwoThreeReceipt.json').read_bytes());assert b0['owner']==V[2] and 6 in b0['remaining'];scope0=b0['scope']+[V[2],6,W6,2];w=NODES[depth]
    bank={str(c[0][0]):c for f in ('X30TwoOwnersChains.jsonl','X30TwoSixSquareChain.json','X30TwoSixSquareMoreChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};R=PrimeRegistry(bank);o=registry();ck=lambda q:R(q) if str(q) in bank else o(q)
    p,_,B,s,c=problem(30);assert c.d%CF==0 and ck(CF);old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows,lambda:ck,small_rows
    try:
        for q,e in ((p,2),(V[2],6),(W6,2),*((q,2) for q in NODES[:depth])):_,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        sc=scope0+[x for q in NODES[:depth] for x in (q,2)];assert sc[:11]==[2,6,2,719850697,30,p,2,V[2],6,W6,2] and c.d%w==0 and ck(w)
        roots=(F[2][6],(3,J),FJ,FK);assert all(sigma(q,e)==prod(f) and all(ck(t) for t in f) for (q,e),f in zip(((V[2],6),(W6,2),(J,2),(K,2)),roots))
        b=set(FIXED[30])|set(OUTPUT[30][2])|set(T.O.primes(3000))|{p,V[2],W6}|{q for f in roots[:2+depth] for q in f}|({CF} if common else set());n=tuple(sorted(q for q in b if c.d%q==0));ban={5};j=A.classes(B,s,c,n,ban);ban|={q for q in (7,11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(y*A.ratio(q,1 if q%4==1 else 2)>2 for y,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,JJ in j.values() for e in JJ[w]});sel=sel or live;assert set(sel)<=set(live);print('live',w,live,sorted(ban),file=sys.stderr,flush=True);out=[]
        for e,t,a in L.split(B,s,c,w):
            if e not in sel:continue
            f=FS[w].get(e,());assert sigma(w,e)%prod(f)==0 and all(ck(q) for q in f)
            if (w,e) in FULL:assert sigma(w,e)==prod(f)
            bb=b|set(f);scope=sc+[w,e];pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:x=dict(closed=True,banned_output=pre)
            elif e%2:x=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(scope,B,t,a,bb,ban);x=G.run(0,0)
                if crt and not x['closed'] and x.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1);va,Y=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%v for v in ban));u=va['counts'];ok=not(va['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                        if ok:
                            for i,(k,Z1) in enumerate(bl):
                                if va['merged'][i]:cs.append(scan(ts,k,Z1,Y[i+1],va['merged'][i],1000001,128,1000000000000,va['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                        x.update(closed=ok and all(not(r['guarded'] or r['oversize'] or r['divisors']) for r in cs),geometry=u,carrier=cs)
            out.append(dict(x,scope=scope,height=e));print(depth,e,x,file=sys.stderr,flush=True)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [r['height'] for r in out]==sel;m=[k for k in live if not any(r['height']==k and r['closed'] for r in out)]
    return dict(scope=sc,owner=w,live=live,remaining=m,closed=not m,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('depth',type=int,choices=range(len(NODES)));p.add_argument('sel',type=int,nargs='*');p.add_argument('--crt',action='store_true');p.add_argument('--without-common',action='store_true');a=p.parse_args();print(json.dumps(run(a.depth,a.sel,a.crt,not a.without_common),sort_keys=True))
