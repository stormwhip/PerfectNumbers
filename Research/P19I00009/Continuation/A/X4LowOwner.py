"""Exact nested mandatory outputs for the lowest unresolved x4 sextic rows."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticMid import N,H,Q,FIXED,T,A,G,L,problem,split,sigma,registry,small_rows,geometry,D,discount_gate,blocks,scan
from X8SquareAxis import price
import X8SquareAxis as X
from GroupedFast import lower
from BigPrime import PrimeRegistry

F={(4,1):(6376873,32838208057),(4,2):(3,19,73,4381159,215705761,44605247386985317),(4,6):(1372629371,229991244827915663),
   (4,8):(3,3,19,37,37,73,1549,4381159,215705761,44605247386985317),(4,10):(2861,300186144972585228681677),(4,12):(157,2237,14327,135301921,845540868262429),(4,16):(239,8297,69259),(4,18):(1103,40357),(4,20):(3,19,73,337,1093,4381159,215705761,44605247386985317),(4,21):(23,2861),(4,22):(47,),(4,25):(157,2237,14327),(4,26):(3,3,3,19,37,37,73,379,1549,15877,4381159,215705761,44605247386985317),
   (8,1):(23,389190999917),(8,6):(166909,4735294119279537861212700409211,41657864922855661529208452432285493868930613),(8,10):(1199916917,251805908069,407169079153,2600062589006263349,80417004244884399594503,131486942968768394292168823865375716283300404730099591503877),(8,12):(53,),(8,13):(23,29,197,166909),(8,16):(137,307,13907,46309),(8,18):(2851,),(8,21):(23,89),(8,22):(139,),(8,25):(23,53),(8,28):(18329,),(8,30):(311,),(8,33):(23,137,307,13907,46309),
   (10,6):(113,421,13469),(10,10):(11,683,116953),(10,12):(10531,36739),
   (12,2):(3,8689,18003730374001,385468160232599234545206706637603771792970698784404753793085477321),(12,4):(61,271,1979634439618932299840482794633454072078101487964618317184919562846558555390593091354174352048548050415890826879575110797031106766986753597858104037432246632671031),
   (12,6):(43,127,10781),(12,8):(3,3,3457,8689,35533),(12,10):(89,89,991),
   (14,1):(51559779486866137261,),(14,6):(113,197,1667,19867,161071),(14,12):(79,),(14,13):(113,197,1667,2143,19867,161071),(14,18):(30781,),
   (16,4):(131,1645660488694095513567553058305096713596084619877704727394833106147587588916863402583274188976485083714038791815957467862022228387443779924562354435150400406130253932442803727556029267831241582624592308582461288376019811468955597199399593738016458398174291),(16,6):(15149,),
   (18,2):(3,13,547,9109,76099,116368003,3150637310803,171517526534392981,5743709228276921311),(18,6):(29,43,113),(18,8):(3,3,13,547,9109,76099,116368003,3150637310803,171517526534392981,5743709228276921311),(18,10):(7789,),(18,12):(1613,2549)}


def run(e,selected):
    d=Path(__file__).resolve().parent;r=json.loads((d/'X4SexticEightReceipt.json').read_bytes());assert e in r['sextic_remaining'] and r['sextic_owner']==Q
    files=('X4SexticMidChains.jsonl','X4LowOwnerChains.jsonl')+(() if e!=8 else ('X4LowEightChains.jsonl','X4LowOwner8H6Chains.jsonl'))
    bnk={str(z[0][0]):z for name in files for l in (d/name).read_bytes().splitlines() if isinstance((z:=json.loads(l)),list)}
    extra={4:('X4LowOwner4H10Chain.json',300186144972585228681677),12:('X4LowOwner12SquareChain.json',385468160232599234545206706637603771792970698784404753793085477321)}
    if e in extra:
        name,num=extra[e];t=json.loads((d/name).read_bytes());assert t[0][0]==num;bnk[str(num)]=t
    R=PrimeRegistry(bnk);base=registry()
    def ck(q):return R(q) if str(q) in bnk else base(q)
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==6);_,s,c=next(v for v in split(B,s,c,Q) if v[0]==e)
    f=N.get(e,H.get(e,()));U=max(f);sc=r['scope']+[Q,e]
    assert sc==[2,6,2,719850697,4,p,6,Q,e] and sigma(Q,e)==prod(f) and all(ck(q) for q in f) and c.d%U==0
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(f);ban={5,7}
    old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows,lambda:ck,small_rows
    try:
        n={q:T.R.C.valuation(c.d,q) for q in b if c.d%q==0};j=A.classes(B,s,c,tuple(sorted(n)),ban)
        ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(v*A.ratio(q,1 if q%4==1 else 2)>2 for v,_ in j.values())}
        j=A.classes(B,s,c,tuple(sorted(n)),ban);live=sorted({h for _,J in j.values() for h in J[U]});sel=selected or live
        assert set(sel)<=set(live);result={}
        for h,t,a in L.split(B,s,c,U):
            if h not in sel:continue
            f=F.get((e,h),());assert sigma(U,h)%prod(f)==0 and all(ck(q) for q in f)
            bank=b|set(f);sc1=sc+[U,h];pre=[q for q in ban if a.sigma%q==0]
            if pre:z=dict(closed=True,banned_output=pre)
            elif h%2:z=price(B,t,a,bank)
            else:
                G.branch=lambda *_:(sc1,B,t,a,bank,ban);z=G.run(0,0);assert z['scope']==sc1
                if not z['closed'] and z.get('floors',[0])[0]>2400:
                    n={q:T.R.C.valuation(a.d,q) for q in bank if a.d%q==0};bl=blocks(t,a,n)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);gate=discount_gate(B,rows,a,n)
                        try:g,V=geometry(B,rows,a,ts,n,bl,lambda q,k:gate(q,k) and q not in ban and all(sigma(q,k)%p for p in ban))
                        except (AssertionError,NotImplementedError):g=None
                        if g:
                            u=g['counts'];okay=not(g['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                            if okay:
                                for i,(d0,Z) in enumerate(bl):
                                    if g['merged'][i]:cs.append(scan(ts,d0,Z,V[i+1],g['merged'][i],1000001,128,1000000000000,g['geometry_order_pairs'][i],False,True,True))
                                assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                            z.update(closed=okay and all(not(v['guarded'] or v['oversize'] or v['divisors']) for v in cs),geometry=u,carrier=cs)
            result[h]=dict(z,scope=sc1,height=h);print(e,h,z,flush=True,file=sys.stderr)
        assert set(result)==set(sel)
        remain=[h for h in live if not result.get(h,{}).get('closed')]
        return dict(scope=sc,owner=U,bans=sorted(ban),live=live,remaining=remain,closed=not remain,results=[result[h] for h in sorted(result)],new_original_exclusions=[])
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int);p.add_argument('nested',type=int,nargs='*');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height,a.nested)
    if a.check:
        if a.nested:
            suffix={(12,(4,6,8,10)):'Upper',(4,(12,)):'H12',(4,(10,)):'H10',(4,(8,13,16,18,20,21,22,25,26)):'Upper',(8,(10,13,16,18,21,22,25,28,30,33)):'Upper',(8,(12,)):'H12',(4,(8,13,16,18,20,21,22,25,26)):'Upper',(8,(10,)):'H10',(8,(13,16,18,21,22,25,28,30,33)):'Upper'}[a.height,tuple(a.nested)]
        else:suffix='Strong' if a.height==18 else ''
        assert z==json.loads(Path(__file__).with_name(f'X4LowOwner{a.height}{suffix}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
