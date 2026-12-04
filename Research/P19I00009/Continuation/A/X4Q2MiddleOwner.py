"""Exact split of the fully factored output of middle x4/Q2 mandatory owners."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowTwo import Q,H,FIXED,T,A,G,D,L,problem,sigma,registry,small_rows
from BigPrime import PrimeRegistry

BASE={
    (331711,18):(45677,155003,108435842591,3079416971289016049271192434619816601186663545748457574650866153116606522355649),
    (331711,22):(47,139,26497,865834911060841,190973923651866864786053467150027812539318250437549288584254641332005756853201308589523876484019333),
    (418699,18):(316769,6580347406047083,193100423913721506779,262926170057314675893589,1477839003030081805207427963548535273),
}
F0={
    (331711,18):{2:(24043,736452100246543,63510768345214436182711,8432502324276575801605797837596490185611220224059073003403843027513066308944959212532984683480137584711837334291409),4:(11,71,131,434761)},
    (331711,22):{2:(3,277,367),4:(378901,)},
    (418699,18):{2:(439,3727,14629,6211542151,291540363927413941),4:(),6:(3109,),8:(37,73,439,3727,14629),10:(67,397,1123)},
}


def run(u,h):
    d=Path(__file__).resolve().parent;b0=json.loads((d/'X4SexticThreeReceipt.json').read_bytes());assert 2 in b0['sextic_remaining'];f=BASE[u,h];w=max(f)
    bk={str(c[0][0]):c for ln in (d/'X4LowTwoMiddleNewChains.jsonl').read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry();ck=lambda q:R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);old=(L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,L.split,ck,small_rows,lambda:ck,small_rows
    try:
        for q,e in ((p,6),(Q,2),(u,h)):_,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        scope=b0['scope']+[Q,2,u,h];assert scope==[2,6,2,719850697,4,p,6,Q,2,u,h] and sigma(u,h)==prod(f) and c.d%w==0 and all(ck(q) for q in f)
        bb=set(FIXED[4])|{Q,u}|set(T.O.primes(3000))|set(H[2])|set(f);n=tuple(sorted(q for q in bb if c.d%q==0));ban={5,7};cohorts=A.classes(B,s,c,n,ban);live=sorted({e for _,I in cohorts.values() for e in I[w]});out=[]
        for e,t,a in L.split(B,s,c,w):
            if e not in live:continue
            z=F0[u,h][e];assert sigma(w,e)%prod(z)==0 and all(ck(q) for q in z)
            if (u,h,e)==(331711,18,2):assert sigma(w,e)==prod(z)
            sc=scope+[w,e];names=bb|set(z)
            if (u,h,e)==(331711,18,2):
                j=max(z);nn=tuple(sorted(q for q in names if a.d%q==0));jj=A.classes(B,t,a,nn,ban);assert a.d%j==0 and ck(j) and sorted({k for _,I in jj.values() for k in I[j]})==[2]
                _,v,b=next(o for o in L.split(B,t,a,j) if o[0]==2);extra=(103,853,1039);assert sigma(j,2)%prod(extra)==0 and all(ck(q) for q in extra)
                ss=sc+[j,2];G.branch=lambda *_:(ss,B,v,b,names|set(extra),ban);y=G.run(0,0);assert y['scope']==ss
                x=dict(scope=sc,closed=y['closed'],nested_owner=j,nested_live=[2],nested=y)
            else:G.branch=lambda *_:(sc,B,t,a,names,ban);x=G.run(0,0)
            assert x['scope']==sc;out.append(dict(x,height=e));print(e,x,file=sys.stderr,flush=True)
    finally:L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [x['height'] for x in out]==live;rem=[x['height'] for x in out if not x['closed']]
    return dict(scope=scope,owner=w,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('owner',type=int);p.add_argument('height',type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.owner,a.height)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4Q2MiddleOwner{a.owner}H{a.height}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
