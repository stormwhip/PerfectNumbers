"""Exact final x4/Q4/U2/V6 partition by compulsory owner 215705761."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourSixOnly import run as prior
from X4LowFourSquare import A,D,F,FIXED,G,L,N,Q,T,U,V,X,problem,lower,price,registry,sigma,small_rows
from BigPrime import PrimeRegistry

W=215705761
J2,J28,J30=22445236634971,3349333657,1832969
K2=626153349668311583
F0={1:(2,263,410087),2:(3,691,J2),16:(953,),18:(171799,),22:(15641,58789),28:(2867231,138608807,J28),30:(J30,),33:(2,263,307,953,7481,26249,75277,410087),36:(593,22571),37:(2,263,4523,171799,410087)}
F1={
    2:{6:(43413535301588299,2945235166159031421964612006579896308084998772825840797683200023),12:(1171,4857269,28508819,K2),22:()},
    28:{1:(2,11,599,254161),4:(125844330521368979540211241184599606901,),6:(2446651023617031610499,577003507958823220306609602576371093),9:(2,11,541,599,254161),12:(2764841,)},
    30:{4:(28411,397314300593810352751),10:(428106120974442538548339697592610480272176566434340294212347651,),12:(547,45553,2878052010002599,20056665403812724369583791832707352726266548261456409),16:(80989,)},
}


def run(selected=()):
    d=Path(__file__).resolve().parent;pr=prior(False);assert pr==json.loads((d/'X4LowFourSixOnlyReceipt.json').read_bytes()) and pr['remaining']==[6]
    bk={str(c[0][0]):c for ln in (d/'X4LowFourSixNewChains.jsonl').read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry();ck=lambda q:R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);w=pr['owner'];old=(L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower)
    L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower=ck,L.split,ck,small_rows,lambda:ck,small_rows,ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B)
    def check(q,e,f,full=False):
        x=sigma(q,e);assert x%prod(f)==0 and all(ck(v) for v in f)
        if full:assert x==prod(f)
    def cohort(t,a,b,ban,wide=False):
        n=tuple(sorted(q for q in b if a.d%q==0));assert all(ck(q) for q in n);ban=set(ban)
        while True:
            j=A.classes(B,t,a,n,ban)
            if not wide or not j:return j,ban,n
            new={q for q in T.O.primes(3000) if q>2 and q not in n and q not in dict(t.exact) and q not in ban and all(v*A.ratio(q,1 if q%4==1 else 2)>2 for v,_ in j.values())}
            if not new:return j,ban,n
            ban|=new
    def vals(j,q):return sorted({h for _,I in j.values() for h in I[q]})
    def cheap(t,a,b,ban,wide=False):
        j,_,n=cohort(t,a,b,ban,wide);v0={q:T.R.C.valuation(a.d,q) for q in n}
        pay=[(u,a.x*a.d*prod(q**(E[0]-v0[q]) for q,E in I.items())) for u,(_,I) in j.items()]
        return dict(closed=all(v>B for _,v in pay),floors=[[u,len(str(v))-1] for u,v in pay])
    def calc(sc,t,a,bb,ban,e):
        G.branch=lambda *_:(sc,B,t,a,bb,ban)
        x=price(B,t,a,bb) if e%2 else G.run(0,0)
        return dict(x,scope=sc,height=e)
    try:
        for q,e in ((p,6),(Q,4),(U,2),(w,6)):_,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        scope=pr['scope']+[w,6];assert scope==[2,6,2,719850697,4,p,6,Q,4,U,2,V[2],6] and ck(W) and c.d%W==0
        check(U,2,F[4,2],True);check(w,6,(127,491));bb=set(FIXED[4])|{Q,U,w,127,491}|set(T.O.primes(3000))|set(N[4])|set(F[4,2]);j,ban,_=cohort(s,c,bb,{5,7},True);live=vals(j,W);assert live==list(F0);sel=list(selected) or live;assert set(sel)<=set(live);out=[]
        for e,t,a in L.split(B,s,c,W):
            if e not in sel:continue
            f=F0[e];check(W,e,f,e in (1,2));sc=scope+[W,e];names=bb|set(f)
            if e not in F1:
                x=cheap(t,a,names,ban) if e in (33,36,37) else calc(sc,t,a,names,ban,e)
            else:
                q=max(f);j1,bn,n=cohort(t,a,names,ban,e==2);assert q in n;Hj=vals(j1,q);assert Hj==list(F1[e]);ys=[]
                for k,v,b in L.split(B,t,a,q):
                    if k not in Hj:continue
                    fs=F1[e][k];check(q,k,fs,(e,k) in ((2,6),(28,1),(28,4),(28,6),(30,4),(30,10),(30,12)))
                    st=sc+[q,k];ns=names|set(fs)
                    if (e,k)==(2,12):
                        j2,bn2,n=cohort(v,b,ns,bn,True);assert K2 in n and vals(j2,K2)==[6]
                        _,y,d2=next(z for z in L.split(B,v,b,K2) if z[0]==6);check(K2,6,(43,));r0=cheap(y,d2,ns|{43},bn2,True);y0=dict(r0,scope=st+[K2,6],height=6)
                        y=dict(scope=st,height=k,closed=y0['closed'],owner=K2,live=[6],bans=sorted(bn2),results=[y0])
                    elif (e,k)==(28,1) or (e,k)==(2,6):y=calc(st,v,b,ns,bn,k)
                    else:y=cheap(v,b,ns,bn)
                    ys.append(dict(y,scope=st,height=k))
                assert [y['height'] for y in ys]==Hj;x=dict(closed=all(y['closed'] for y in ys),owner=q,live=Hj,bans=sorted(bn),results=ys)
            out.append(dict(x,scope=sc,height=e));print(out[-1],file=sys.stderr,flush=True)
    finally:L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower=old
    assert [x['height'] for x in out]==sel;good={x['height'] for x in out if x['closed']};rem=[k for k in live if k not in good]
    return dict(scope=scope,owner=W,live=live,remaining=rem,closed=not rem,bans=sorted(ban),results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',type=int,nargs='*');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.heights)
    if a.check:assert not a.heights and z==json.loads(Path(__file__).with_name('X4LowFourWReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
