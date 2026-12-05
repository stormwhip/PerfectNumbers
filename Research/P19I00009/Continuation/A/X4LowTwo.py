"""Strict paid support census on x4 Q2 compulsory 331711/418699 domains."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import Q,H,FIXED,T,A,G,L,problem,split,sigma,registry,small_rows,geometry,D,blocks,discount_gate,scan
from BigPrime import PrimeRegistry

F={331711:{6:(379,3384389,329984299,3147369918751493),10:(89,2069,286601959071341,551084089449849253,554565081382566277),12:(443,21841,29173,810757388559363410596679,7754816752911998633338041523633),
            16:(137,1259,2347,8093,55217,87573158135705177403744546974747,1356271200777904581667412180016242105311),18:(45677,155003),22:(47,139,26497),28:(233,163652200082765221221574796895680149461907654938281413900279798002949789367070298323481656093064072530345632288144975998174168080543507094817090214883033),30:(3163,1326472725033617150872261287103395916263096354078773865402621699550192033071416033965181062818434515863919060684567787193733355135811837619862966635682291750861587),36:(149,),46:(84131,108289),48:(379,),52:(107,2333),58:(20887,),66:(7237,),70:(853,27407),76:(89,379,2069),78:(49139,),82:(167,1163)},
   418699:{2:(3,127,460129321),4:(751,36128231,1132718771521),8:(3,3,37,127,21494071,460129321,2258238898729057746432421),10:(3719,6997,121727,143881,363322132855134870157642102174629050561),12:(9491,3058525794921699020109710815539783590671186160366277895694897411),14:(3,61,127,751,60601,36128231,1132718771521,460129321,3929011,65031157104964145167583927548831),18:(316769,),24:(101,151,751),28:(59,76039),32:(3,67,127,397,3719,6997,121727,143881,363322132855134870157642102174629050561),36:(223,217339),38:(3,127,9491,3058525794921699020109710815539783590671186160366277895694897411),42:(31649,)}}


def run(U,selected,crt):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X4SexticThreeReceipt.json').read_bytes());assert 2 in p0['sextic_remaining']
    bank0={str(z[0][0]):z for line in (d/'X4LowTwoChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(line)),list)};R=PrimeRegistry(bank0);base=registry()
    def ck(q):return R(q) if str(q) in bank0 else base(q)
    p,_,B,s,c=problem(4);_,s,c=next(z for z in split(B,s,c,p) if z[0]==6);_,s,c=next(z for z in split(B,s,c,Q) if z[0]==2);sc=p0['scope']+[Q,2]
    assert sc==[2,6,2,719850697,4,p,6,Q,2] and c.d%U==0 and ck(U) and sigma(Q,2)==prod(H[2])
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(H[2]);ban={5,7};n=tuple(sorted(q for q in b if c.d%q==0));assert all(ck(q) for q in n)
    old=(G.cert,G.small_rows,G.branch,A.split,L.cert,D.registry,D.small_rows);G.cert,G.small_rows,A.split,L.cert,D.registry,D.small_rows=ck,small_rows,L.split,ck,lambda:ck,small_rows
    try:
        j=A.classes(B,s,c,n,ban);live=sorted({h for _,J in j.values() for h in J[U]});sel=selected or live
        assert set(sel)<=set(live);out=[]
        for h,t,a in L.split(B,s,c,U):
            if h not in sel:continue
            fs=F[U].get(h,());assert sigma(U,h)%prod(fs)==0 and all(ck(q) for q in fs)
            bank=b|set(fs);s1=sc+[U,h];G.branch=lambda *_:(s1,B,t,a,bank,ban);z=G.run(0,0);assert z['scope']==s1
            if crt and not z['closed'] and z.get('floors',[0])[0]>2400:
                n1={q:T.R.C.valuation(a.d,q) for q in bank if a.d%q==0};bl=blocks(t,a,n1)
                if bl:
                    rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1)
                    try:v,W=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban))
                    except (AssertionError,NotImplementedError):pass
                    else:
                        a0=v['counts'];yes=not(v['interior'] or a0['named_placement'] or a0['ordinary_placement'][0]);cs=[]
                        if yes:
                            for i,(k,Z) in enumerate(bl):
                                if v['merged'][i]:cs.append(scan(ts,k,Z,W[i+1],v['merged'][i],1000001,128,1000000000000,v['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(a0['ordinary_placement'][1:]))
                        z.update(closed=yes and all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in cs),geometry=a0,carrier=cs)
            out.append(dict(z,height=h));print(U,h,z,flush=True,file=sys.stderr)
        assert [z['height'] for z in out]==sel
    finally:G.cert,G.small_rows,G.branch,A.split,L.cert,D.registry,D.small_rows=old
    rem=[h for h in live if not any(z['height']==h and z['closed'] for z in out)]
    return dict(scope=sc,owner=U,closed=not rem,live=live,remaining=rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('owner',type=int,choices=tuple(F));p.add_argument('nested',type=int,nargs='*');p.add_argument('--crt',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.owner,a.nested,a.crt)
    if a.check:assert not a.nested and z==json.loads(Path(__file__).with_name(f'X4LowTwo{a.owner}'+('Crt' if a.crt else '')+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
