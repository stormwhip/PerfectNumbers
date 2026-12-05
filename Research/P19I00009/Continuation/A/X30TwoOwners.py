"""Force exact larger owners in the four lowest unresolved x30 h2/V32587 branches."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LastAxis import V,F,T,A,L,G,X,D,problem,split,sigma,registry,small_rows,lower,price,FIXED,OUTPUT,geometry,blocks,discount_gate,scan
from BigPrime import PrimeRegistry
W4=3058307844491;W6=7062097172551;W10=370125326350664282141129;W12=137852851624796222501887
WR={4:W4,6:W6,10:W10,12:W12}
J=16624405491519963588340051;K=399125237949680876551;Z=8330808751045994545913777944982287019393051093059639521526809337902001181890751
P=44164982278708976404779998317921025977125288568477256703352095610012416096234588555704426086371967081340614211903400418929376676117
S=264719360066419860451076227801037959379011;M=9476689265403446250862585885774473467;N=86343679395164942946952404836450671991
FS={4:{2:(7,13,14255550289,7210029116527),6:(M,N),8:(7,13,397,14255550289,7210029116527),12:(443,),20:(7,13,14255550289,7210029116527,M,N),26:(7,13,397,14255550289,7210029116527)},
    6:{2:(3,J),6:(7,953),8:(3,3,112573,J,316270549333,1161416219304672939746348875291083487535277275137230844699939),10:(23,67,29569),12:(79,1008242394353528491,193202269037648571588618150066288180848729859251336201384066105558010234171813251424575614963839856852992385974091307502584527105119517),16:(74699,),20:(3,7,43,953,5167,27847,33181,J),22:(3037,),26:(3,3,3,1999,3457,112573,392851,J)},
   10:{2:(13,199,17881,107807599,68825727457,K),4:(31,3511,5791,3574061,Z),6:(7,953,1877,4649,P),8:(13,199,883,17881,667999,107807599,68825727457,K),10:(11,2663),12:(53,),14:(13,31,199,3361,3511,5791,17881,40771,963031,107807599,68825727457,K,3574061,Z)},
   12:{2:(3,23929,S),4:(11,41,61211,805111,19326431,9515485507631,18344262430402871,85390073086526878361,56404140785410640171161),6:(592358131,),8:(3,3,19,23929,S),12:(13,),14:(3,11,41,61,151,241,23929,61211,158731,805111,S)}}
FULL={(4,2),(4,6),(6,2),(10,2),(10,4),(10,6),(12,2),(12,4),(6,8),(6,12)}

def run(h,sel,crt):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X30LowerOneReceipt.json').read_bytes());assert p0['remaining']==[2];v=V[2];w=WR[h]
    bk={str(z[0][0]):z for f in ('X30LastChains.jsonl','X30TwoOwnersChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(30);_,s,c=next(z for z in split(B,s,c,p) if z[0]==2);_,s,c=next(z for z in split(B,s,c,v) if z[0]==h)
    sc=p0['scope']+[p,2,v,h];assert sc==[2,6,2,719850697,30,p,2,v,h] and c.d%w==0 and sigma(v,h)==prod(F[2][h]);b=set(FIXED[30])|{p,v}|set(OUTPUT[30][2])|set(F[2][h])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));assert w in n and all(ck(q) for q in n);ban={5}
    o=(X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),L.split,ck,ck,small_rows,lambda:ck,small_rows
    try:
        j=A.classes(B,s,c,n,ban);ban|={q for q in (7,11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(y*A.ratio(q,1 if q%4==1 else 2)>2 for y,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,JJ in j.values() for e in JJ[w]});sel=sel or live;assert set(sel)<=set(live);out=[]
        for e,t,a in L.split(B,s,c,w):
            if e not in sel:continue
            f=FS[h].get(e,());assert sigma(w,e)%prod(f)==0 and all(ck(q) for q in f)
            if (h,e) in FULL:assert sigma(w,e)==prod(f)
            bb=b|set(f);s1=sc+[w,e];pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:z=dict(closed=True,banned_output=pre)
            elif e%2:z=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(s1,B,t,a,bb,ban);z=G.run(0,0)
                if crt and not z['closed'] and z.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1);va,Y=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban));u=va['counts'];ok=not(va['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                        if ok:
                            for i,(k,Z1) in enumerate(bl):
                                if va['merged'][i]:cs.append(scan(ts,k,Z1,Y[i+1],va['merged'][i],1000001,128,1000000000000,va['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                        z.update(closed=ok and all(not(y['guarded'] or y['oversize'] or y['divisors']) for y in cs),geometry=u,carrier=cs)
            out.append(dict(z,scope=s1,height=e));print(h,e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=o
    assert [x['height'] for x in out]==sel;rem=[e for e in live if not any(x['height']==e and x['closed'] for x in out)];return dict(scope=sc,owner=w,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('nested',type=int,choices=tuple(WR));p.add_argument('select',type=int,nargs='*');p.add_argument('--crt',action='store_true');a=p.parse_args();print(json.dumps(run(a.nested,a.select,a.crt),sort_keys=True))
