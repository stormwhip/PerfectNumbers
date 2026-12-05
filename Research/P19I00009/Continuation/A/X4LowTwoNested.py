"""Conditional x4 Q2 deeper exact owner placements for fully factored first branches."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowTwo import Q,H,F,FIXED,T,A,G,L,problem,split,sigma,registry,small_rows
from X4LowOwner import X,price,lower
from BigPrime import PrimeRegistry

H0={331711:16,418699:14}
W={q:max(F[q][h]) for q,h in H0.items()}
J=1409683798136842872848451725657001751995153688609001787939005131
P=253381871980750171793717996365952830158403413444937938356909950970705975317746308894834459727511123820990518809378554546752791708975039567616125994927173375326560219625284844831964906434560420757976560230997321485408480950114020067615204283991577074229581390633622060379079666654545073867055198302959388505187863798088532942632900008541904066024284204732439501664052904604661348919832133
F0={331711:{6:(421,),10:(83117,P)},418699:{2:(3,J),8:(3,3,J),10:(179939,),12:(10427,)}}


def run(q,sel):
    d=Path(__file__).resolve().parent;b0=json.loads((d/'X4SexticThreeReceipt.json').read_bytes());assert 2 in b0['sextic_remaining'];h=H0[q];w=W[q]
    bk={str(c[0][0]):c for f in ('X4LowTwoChains.jsonl','X4LowTwoNestedChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry();ck=lambda q:R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows
    try:
        for x,e in ((p,6),(Q,2),(q,h)):_,s,c=next(z for z in L.split(B,s,c,x) if z[0]==e)
        sc=b0['scope']+[Q,2,q,h];f=F[q][h];assert sc==[2,6,2,719850697,4,p,6,Q,2,q,h] and c.d%w==0 and sigma(q,h)==prod(f) and all(ck(x) for x in f)
        b=set(FIXED[4])|{Q,q}|set(T.O.primes(3000))|set(H[2])|set(f);n=tuple(sorted(x for x in b if c.d%x==0));ban={5,7};j=A.classes(B,s,c,n,ban);ban|={x for x in T.O.primes(100) if x>2 and x not in ban and x not in n and x not in dict(s.exact) and all(y*A.ratio(x,1 if x%4==1 else 2)>2 for y,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,I in j.values() for e in I[w]});sel=sel or live;assert set(sel)<=set(live);print('live',q,w,live,sorted(ban),file=sys.stderr,flush=True);out=[]
        for e,t,a in L.split(B,s,c,w):
            if e not in sel:continue
            f=F0[q].get(e,());assert sigma(w,e)%prod(f)==0 and all(ck(x) for x in f)
            if (q,e) in ((331711,10),(418699,2)):assert sigma(w,e)==prod(f)
            p0=sorted(x for x in ban if a.sigma%x==0);scope=sc+[w,e];bb=b|set(f)
            if p0:z=dict(closed=True,banned_output=p0)
            elif e%2:z=price(B,t,a,bb)
            elif (q,e)==(418699,2):
                n1=tuple(sorted(x for x in bb if a.d%x==0));assert J in n1 and all(ck(x) for x in n1);jb=A.classes(B,t,a,n1,{5,7})
                bn={5,7}|{x for x in T.O.primes(175) if x>2 and x not in n1 and x not in dict(t.exact) and all(y*A.ratio(x,1 if x%4==1 else 2)>2 for y,_ in jb.values())};jc=A.classes(B,t,a,n1,bn)
                if not jc:z=dict(closed=True,reason='no Euler cohort after exact local abundance bans',bans=sorted(bn),prior_cohorts=list(jb))
                else:G.branch=lambda *_:(scope,B,t,a,bb,bn);z=G.run(0,0)
            else:G.branch=lambda *_:(scope,B,t,a,bb,ban);z=G.run(0,0)
            out.append(dict(z,scope=scope,height=e));print(e,z,file=sys.stderr,flush=True)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch=old
    assert [z['height'] for z in out]==sel;m=[e for e in live if not any(z['height']==e and z['closed'] for z in out)]
    return dict(scope=sc,owner=w,live=live,remaining=m,closed=not m,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('owner',type=int,choices=tuple(H0));p.add_argument('sel',type=int,nargs='*');a=p.parse_args();print(json.dumps(run(a.owner,a.sel),sort_keys=True))
