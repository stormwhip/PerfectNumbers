"""Three additional high bases A/B: compress nominal cube of interruption labels by role-specific optimism."""
import sys
from pathlib import Path
from collections import defaultdict,deque,Counter
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from TwoHigh import *

def run(h):
    p,X,D=get(h);rev,fixed=wheel();S=build_table(1200,(3,p),set(Chains.main()['nodes401']))['S']; small=sorted(sm-fixed-ban);L=sorted((set(graph)|sm|S)-fixed-ban)
    n=0;N=X
    while N*(T+1)**2<=B:n+=1;N*=(T+1)**2
    tail=n*price(T+1)+price(p)+price(797161);lim=2*SCALE//7
    out=[]; num=0; pairc=0; survivors=0; seen=[]
    for z in sorted(S):
        par=basegraph(z,rev);bp=[];bn=[];ex=defaultdict(list)
        for r in small:
            if r==z:continue
            if r not in par:(bp if r%3==1 else bn).append(r);continue
            x=r
            while x in par and x not in ban and x!=797161:ex[x].append(r);x=par[x]
        base=tail+price(z)+sum(price(r) for r in bp[:12]+bn); labs=[0]+[u for u in L if u!=z and not (u in S and u<z)]
        weights={w:price(w or T+1)+sum(price(r) for r in ex[w]) for w in labs};labs.sort(key=lambda x:-weights[x]);basepos=bp[:14]
        for ix,w in enumerate(labs):
            if base+weights[w]*2<lim:break
            wneg=[r for r in ([z,w] if w else [z]) if r%3==2 and D%r];
            for u in labs[ix:]:
                if base+weights[w]+weights[u]<lim:break
                if u and w==u:continue
                # Both unnamed modeled by one generic in all upper bounds.
                num+=1
                added=set(ex[w]+ex[u]);xx={w,u};pos=sorted(r for r in basepos+list(added) if r%3==1 and r not in xx)[:12]
                v0=tail+price(z)+price(w or T+1)+price(u or T+1)+sum(price(r) for r in pos)
                if v0+sum(price(r) for r in bn+list(added) if r%3==2)<lim:continue
                if any(max(maybe(v,r,h) for v in (z,w,u) if v!=r)<2 and sum(maybe(v,r,h) for v in (z,w,u) if v!=r)<4 for r in wneg+([u] if u and u%3==2 and D%u else [])):continue
                neg=[r for r in bn+list(added) if r%3==2 and r not in xx and sum(maybe(v,r,h) for v in (z,w,u))>=2]
                if v0+sum(price(r) for r in neg)>=lim:
                    survivors+=1
                    if survivors<20000:seen.append([z,w,u])
        print('z',z,'nominal',num,'surv',survivors,flush=True) if z<=17 else None
    print('three high summary',h,num,survivors,'examples',seen[:40],flush=True);return survivors,seen
if __name__=='__main__':
    for h in (102,108):run(h)
