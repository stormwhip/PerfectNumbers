"""Conditional lower x4 Q4/U2,U6 exact price census."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import N,Q,A,FIXED,T,problem,split,sigma,registry,small_rows,L,F,G,X,price,lower,blocks,discount_gate,geometry,scan,D
from BigPrime import PrimeRegistry
U=max(N[4]);V={2:44605247386985317,6:229991244827915663}
BANK={2:{1:(2,11,678653,2987552173),4:(131,271,24384781,6730657457171,10973110223261,61915179047291970751829181331),6:(127,491),9:(2,11,131,271,678653,746891),10:(881,7789),12:(168487411,)},
      6:{2:(52895972697494243436345133868645233,),4:(11,31,6841,1199419888799701479167054681371104109281194617950675377829982661),8:(19,52895972697494243436345133868645233),10:(23,),12:(13,79,313,2861,10531,20879),14:(11,31,6841,17011),16:(239,),18:(7411,)}}
FILE={2:'Two',6:'Six'}


def run(h,sel,crt):
    d=Path(__file__).resolve().parent;r=json.loads((d/'X4LowFourEightReceipt.json').read_bytes());assert h in r['branches']['4']['remaining'];v=V[h]
    bk={str(z[0][0]):z for ln in (d/f'X4LowFour{FILE[h]}Chains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r0=registry()
    def ck(q):return R(q) if str(q) in bk else r0(q)
    p,_,B,s,c=problem(4);_,s,c=next(z for z in split(B,s,c,p) if z[0]==6);_,s,c=next(z for z in split(B,s,c,Q) if z[0]==4);_,s,c=next(z for z in split(B,s,c,U) if z[0]==h)
    scope=r['scope']+[Q,4,U,h];assert scope==[2,6,2,719850697,4,p,6,Q,4,U,h] and c.d%v==0 and ck(v)
    b=set(FIXED[4])|{Q,U,v}|set(T.O.primes(3000))|set(N[4])|set(F[4,h]);ban={5,7};n=tuple(sorted(q for q in b if c.d%q==0));assert all(ck(q) for q in n) and sigma(U,h)%prod(F[4,h])==0
    old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,hh:lower(T,r,z,hh,B),ck,L.split,ck,small_rows,lambda:ck,small_rows
    out=[]
    try:
        j=A.classes(B,s,c,n,ban);ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban)
        live=sorted({e for _,J in j.values() for e in J[v]});print('live',v,live,ban,flush=True,file=sys.stderr);sel=sel or live;assert set(sel)<=set(live)
        for e,t,a in L.split(B,s,c,v):
            if e not in sel:continue
            f=BANK[h].get(e,());assert sigma(v,e)%prod(f)==0 and all(ck(q) for q in f)
            if (h,e) in ((2,1),(2,4),(6,2),(6,4)):assert sigma(v,e)==prod(f)
            sc=scope+[v,e];bb=b|set(f);pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:z=dict(closed=True,banned_output=pre)
            elif e%2:z=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(sc,B,t,a,bb,ban);z=G.run(0,0)
                if crt and not z['closed'] and z.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1)
                        try:g1,W=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban))
                        except (AssertionError,NotImplementedError):pass
                        else:
                            u=g1['counts'];ok=not(g1['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                            if ok:
                                for i,(k,Z) in enumerate(bl):
                                    if g1['merged'][i]:cs.append(scan(ts,k,Z,W[i+1],g1['merged'][i],1000001,128,1000000000000,g1['geometry_order_pairs'][i],False,True,True))
                            z.update(closed=ok and all(not(x['guarded'] or x['oversize'] or x['divisors']) for x in cs),geometry=u,carrier=cs)
            out.append(dict(z,scope=sc,height=e));print(h,e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [x['height'] for x in out]==sel
    rem=[e for e in live if not any(z['height']==e and z['closed'] for z in out)]
    return dict(scope=scope,owner=v,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('u_height',type=int,choices=tuple(V));p.add_argument('selected',type=int,nargs='*');p.add_argument('--crt',action='store_true');a=p.parse_args();print(json.dumps(run(a.u_height,a.selected,a.crt),sort_keys=True))
