"""Exact conditional nested owner pricing on x30 low remaining primary heights."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import FIXED,T,A,L,G,X,problem,split,sigma,registry,small_rows,price,lower,D,geometry,blocks,discount_gate,scan
from Scout import OUTPUT
from BigPrime import PrimeRegistry
V={2:32587,6:3997956602883069270663941,8:408912809023,10:220843938713727529658505991737028216013577046261,12:75328787171055531673207051967846892233}
W=(110421969356863764829252995868514108006788523131,3220739056343420083347302967207868064399925232707075670507761200252389,63386399339533733295119948443543028176354308586856876807678929600785949257736814469532491835013098253494320595945794987100887782143250326765176132689411995312149555069833425017873379505576591319568440855011799084723709575038021797676083938459291867674994670106224914179678761471)
F={2:{2:(3,7,13,43,61,1483),4:(11,33521,3058307844491),6:(29,5847199667303,7062097172551),8:(3,3,7,13,43,61,109,1483,3662001610909574877095419),10:(67,46619,2795321,417867781,370125326350664282141129),12:(131,291539,70889261,3842215644475547,137852851624796222501887),14:(3,7,11,13,43,61,1483,33521),16:(443,99689,139367),18:(761,1103),20:(3,7,7,13,29,43,61,1483),22:(47,),24:(11,33521),26:(3,3,3,7,13,43,61,109,163,1483,7669,3662001610909574877095419),28:(59,929,1451,382511),30:(311,52081),32:(3,7,13,43,61,67,1483,46619,2795321,417867781,370125326350664282141129),34:(11,29,491,2591,33521,3058307844491,5847199667303,7062097172551),36:(17021,),38:(3,7,13,13,43,61,131,937,1483,61231,291539,70889261,3842215644475547,137852851624796222501887),40:(83,1979399),44:(3,3,7,11,13,43,61,109,1483,33521,1929601,3058307844491,3662001610909574877095419),46:(283,155383),48:(29,3529,980197,5847199667303,7062097172551),50:(3,7,13,43,61,443,1483,99689,139367),54:(11,11,67,33521,46619,2795321,3058307844491,417867781,370125326350664282141129),56:(3,7,13,43,61,761,1103,1483),60:(209719,),62:(3,3,7,7,13,29,43,61,109,1483,5847199667303,7062097172551,3662001610909574877095419),64:(11,131,521,911,33521,291539,1127881,3058307844491,70889261,3842215644475547,137852851624796222501887),66:(269,3083),68:(3,7,13,43,47,61,1483),72:(158849,),74:(3,7,11,13,43,61,1483,33521,3058307844491),76:(29,67,46619,2795321,5847199667303,7062097172551,417867781,370125326350664282141129),78:(317,),80:(3,3,3,3,7,13,43,61,109,163,1483,7669,3662001610909574877095419),82:(167,),84:(11,443,1021,1361,33521,99689,139367,752251,3058307844491),86:(3,7,13,43,59,61,929,1451,1483,382511),88:(179,2137,9257,27947,149521)},
   6:{2:(157,8825995788271,50575323573619759,228073124872754251),6:(7,13259),8:(19,73,157,199,8825995788271,50575323573619759,228073124872754251),10:(67,),12:(79,)},
   8:{2:(3,43,1296199111499917697857),4:(11,11,41,41,71,571,693601,7613581,29694451051,21622272409891),6:(1499,5741,236029989862870253,2301589786747330201995399679746484686266037659),8:(3,3,43,379,1296199111499917697857,4111722765271355225168727103963906995674102067429351986626450910161),10:(209499082747041383398829,623914419363203030429636078136365545663776324544190443340083255057664620171827149094713058277),12:(53,30941,125113),14:(3,11,11,41,41,43,71,571,2731,46051,693601,706921,7613581,29694451051,21622272409891,1296199111499917697857),16:(137,953),18:(229,121259),20:(3,43,1499,5741,8527,1296199111499917697857,236029989862870253,2301589786747330201995399679746484686266037659),24:(11,11,41,41,71,571,693601,793301,7613581,29694451051,21622272409891),26:(3,3,3,43,379,487,4410019,1296199111499917697857),28:(349,),30:(2729,),32:(3,43,27127,1296199111499917697857)},
  10:{1:(2,W[0]),2:(3,7,19,37,433,2719,12619,77743,888091,W[1]),5:(2,3,7,19,37,181,277,433,499,2719,12619,32587,77743,888091,W[1]),6:(29,63113,W[2]),8:(3,3,7,19,37,433,2719,6211,12619,77743,888091,W[1])},
  12:{1:(2,3,12554797861842588612201175327974482039),2:(7,3853,63067,1542420241,384027764815243708909,5631931814061795354414159278897257231),4:(11,311),5:(2,3,3,7,43,43,487,3853,63067,12554797861842588612201175327974482039,1542420241,384027764815243708909,5631931814061795354414159278897257231),8:(7,37,3853,63067,1542420241,384027764815243708909,5631931814061795354414159278897257231),9:(2,3,11,41,311,2411,12554797861842588612201175327974482039)}}
FULL={(2,2),(2,4),(2,6),(2,8),(2,10),(2,12),(6,2),(8,2),(8,4),(8,6),(8,8),(8,10),(10,1),(10,2),(10,6),(12,1),(12,2)}

def run(h,sel,crt=False):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X30LowerFiveReceipt.json').read_bytes());assert h in p0['remaining'];v=V[h]
    files=(() if h==6 else ('X30Last12Chains.jsonl',) if h==12 else ('X30Last8Chains.jsonl',) if h==8 else ('X30LastChains.jsonl',));bk={str(z[0][0]):z for f in files for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);R0=registry()
    def ck(q):return R(q) if str(q) in bk else R0(q)
    p,_,B,s,c=problem(30);_,s,c=next(z for z in split(B,s,c,p) if z[0]==h);scope=p0['scope']+[p,h];assert scope==[2,6,2,719850697,30,p,h] and c.d%v==0 and ck(v)
    b=set(FIXED[30])|{p}|set(T.O.primes(3000))|set(OUTPUT[30][h]);n=tuple(sorted(q for q in b if c.d%q==0));assert all(ck(q) for q in n);ban={5}
    o=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows
    out=[]
    try:
        j=A.classes(B,s,c,n,ban);ban|={q for q in (7,11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,J in j.values() for e in J[v]});sel=sel or live;assert set(sel)<=set(live)
        for e,t,a in L.split(B,s,c,v):
            if e not in sel:continue
            f=F.get(h,{}).get(e,());assert sigma(v,e)%prod(f)==0 and all(ck(q) for q in f)
            if (h,e) in FULL:assert sigma(v,e)==prod(f)
            sc=scope+[v,e];bb=b|set(f);pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:z=dict(closed=True,banned_output=pre)
            elif e%2:z=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(sc,B,t,a,bb,ban);z=G.run(0,0)
                if crt and not z['closed'] and z.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);gate=discount_gate(B,rows,a,n1)
                        dr,ds=D.registry,D.small_rows;D.registry,D.small_rows=lambda:ck,small_rows
                        try:g,W=geometry(B,rows,a,ts,n1,bl,lambda q,k:gate(q,k) and q not in ban and all(sigma(q,k)%p for p in ban))
                        finally:D.registry,D.small_rows=dr,ds
                        u=g['counts'];ok=not(g['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                        if ok:
                            for i,(k,Z) in enumerate(bl):
                                if g['merged'][i]:cs.append(scan(ts,k,Z,W[i+1],g['merged'][i],1000001,128,1000000000000,g['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                        z.update(closed=ok and all(not(x['guarded'] or x['oversize'] or x['divisors']) for x in cs),geometry=u,carrier=cs)
            out.append(dict(z,height=e,scope=sc));print(h,e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch=o
    assert [x['height'] for x in out]==sel;rem=[e for e in live if not any(z['height']==e and z['closed'] for z in out)]
    return dict(scope=scope,owner=v,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,choices=tuple(V));p.add_argument('nested',type=int,nargs='*');p.add_argument('--check',action='store_true');p.add_argument('--crt',action='store_true');a=p.parse_args();z=run(a.height,a.nested,a.crt)
    if a.check:assert not a.nested and z==json.loads(Path(__file__).with_name(f'X30LastAxis{a.height}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
