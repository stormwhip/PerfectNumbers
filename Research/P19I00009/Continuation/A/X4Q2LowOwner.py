"""Exact mandatory-owner branches for lower x4 Q2 scopes."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowTwo import Q,H,FIXED,T,A,G,D,L,problem,sigma,registry,small_rows
from X4LowOwner import X,price,lower
from BigPrime import PrimeRegistry

BASE={(418699,10):(3719,6997,121727,143881,363322132855134870157642102174629050561)}
W0={1:(2,3,1441211171,2003067529,20975744969898747953),2:(31,9829,95221926229,146018175691,15442647048003391,2017655682888963994378748863847233),6:(2003,8233,139480040688866396951893006381905256686917991457421063134044142688650511797818418221598559684694033194238898643700653737641476064717895450651444623813184001187498849677341686546987315316022251210737387057330470400732731945333),8:(31,37,9829),10:(11,89,331,2971,4357,12739,177211)}
J0={1:(2,59,181157,10303351519,9160758004245961),2:(3,13,223,577,256441,19483027,162369679179214911030977864581258659838523117281),4:(11,31,71),6:(631,),8:(3,13,19,73,223,577,256441,19483027,162369679179214911030977864581258659838523117281),9:(2,11,31,59,71,17971,181157,10303351519,9160758004245961),10:(19163,)}


def run():
    d=Path(__file__).resolve().parent;b0=json.loads((d/'X4SexticThreeReceipt.json').read_bytes());assert 2 in b0['sextic_remaining'];u,h=418699,10;f=BASE[u,h];w=max(f)
    bk={str(c[0][0]):c for fn in ('X4LowTwoChains.jsonl','X4Q2LowNewChains.jsonl') for ln in (d/fn).read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry();ck=lambda q:R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);old=(L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower)
    L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower=ck,L.split,ck,small_rows,lambda:ck,small_rows,ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B)
    def known(bb,a):return tuple(sorted(q for q in bb if a.d%q==0))
    def values(t,a,bb,ban,q):
        nn=known(bb,a);assert a.d%q==0 and q in nn and ck(q);co=A.classes(B,t,a,nn,ban);return sorted({k for _,I in co.values() for k in I[q]})
    def calc(sc,t,a,bb,ban,e):
        G.branch=lambda *_:(sc,B,t,a,bb,ban)
        x=price(B,t,a,bb) if e%2 else G.run(0,0)
        return dict(x,scope=sc,height=e)
    try:
        for q,e in ((p,6),(Q,2),(u,h)):_,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        scope=b0['scope']+[Q,2,u,h];assert scope==[2,6,2,719850697,4,p,6,Q,2,u,h] and sigma(u,h)==prod(f) and all(ck(q) for q in f)
        bb=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(H[2])|set(f);ban={5,7};live=values(s,c,bb,ban,w);assert live==list(W0);out=[]
        for e,t,a in L.split(B,s,c,w):
            if e not in live:continue
            f=W0[e];z=sigma(w,e);assert z%prod(f)==0 and all(ck(q) for q in f)
            if e in (1,2,6):assert z==prod(f)
            sc=scope+[w,e];names=bb|set(f)
            if e!=2:x=calc(sc,t,a,names,ban,e)
            else:
                j=max(f);bn=set(ban);n=known(names,a)
                for _ in range(8):
                    co=A.classes(B,t,a,n,bn);assert co
                    new={q for q in T.O.primes(500) if q>2 and q not in n and q not in dict(t.exact) and q not in bn and all(x*A.ratio(q,1 if q%4==1 else 2)>2 for x,_ in co.values())}
                    if not new:break
                    bn|=new
                jl=values(t,a,names,bn,j);assert jl==list(J0);ys=[]
                for k,v,b in L.split(B,t,a,j):
                    if k not in jl:continue
                    fs=J0[k];z=sigma(j,k);assert z%prod(fs)==0 and all(ck(q) for q in fs)
                    if k in (1,2):assert z==prod(fs)
                    ys.append(calc(sc+[j,k],v,b,names|set(fs),bn,k))
                assert [y['height'] for y in ys]==jl;x=dict(scope=sc,height=e,closed=all(y['closed'] for y in ys),nested_owner=j,nested_live=jl,nested_bans=sorted(bn),nested=ys)
            out.append(x);print(e,x,file=sys.stderr,flush=True)
    finally:L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower=old
    assert [x['height'] for x in out]==live;rem=[x['height'] for x in out if not x['closed']]
    return dict(scope=scope,owner=w,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4Q2LowOwner418699H10Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
