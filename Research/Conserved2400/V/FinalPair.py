"""Unreserved full-output integer DP on the last C grid graphs. Hints/prime verifier inherited;
all activation, distinct source charges, abundance and budget computed independently. No lookup score.
"""
from pathlib import Path
import sys
from functools import cache
from math import prod,gcd
from GridCheck import p,s,t,B,strip,sig,val
C=Path(__file__).resolve().parent.parent/'C/Phase2';sys.path.insert(0,str(C));from EmitGraph import emitgraph

def run(i,j,mode=23,head=64):
    rows={p:486,s:i,t:j};T=s**(i-1);X=prod(q**h for q,h in rows.items());S=prod(sig(q,h) for q,h in rows.items());fixed=prod(rows);D=strip(S,fixed);caps={q:h-val(S,q) for q,h in rows.items()};assert caps[s]==i-1
    vs,edges,ck=emitgraph(mode,'special');domain=set(vs)-{p,s,t,19};roots=sorted(z for z in domain if D%z==0);seen=set(roots);todo=roots[:];cand={};kids={}
    for a,b in edges:
        if a in domain and b in domain:cand.setdefault(b,[]).append(a)
    for z in todo:
        assert ck(z) and (z%4!=1 or (z+1)%T)
        for a in cand.get(z,[]):
            if a in seen:continue
            seen.add(a);todo.append(a);kids.setdefault(z,[]).append(a)
    pool=fixed*prod(seen);h0={q:val(D,q)+(val(D,q)%2) for q in roots};num=S*prod(sig(q,h) for q,h in h0.items());den=X*prod(q**h for q,h in h0.items())
    @cache
    def cost(z,h):
        h+=h%2;best=B+1
        for _ in range(head):
            n=z**h
            if n>=best:break
            y=(n*z-1)//(z-1);ch=[(q,val(y,q)) for q in kids.get(z,[]) if y%q==0]
            ab=num*y;de=den*n
            if z in h0:ab*=z**h0[z];de*=sig(z,h0[z])
            for q,e in ch:g=e+e%2;ab*=sig(q,g);de*=q**g
            if ab<=2*de and y%19 and y%s and val(y,t)<=caps[t] and val(y,p)<=caps[p]:
                w=n*strip(y,pool)*prod(cost(q,e) for q,e in ch);best=min(best,w)
            h+=2
        return min(best,z**h)
    score=X*strip(S,pool)*prod(cost(q,h0[q]) for q in roots);print('grid',i,j,'graph nodes',len(seen),'unreserved floor',len(str(score))-1,flush=True);assert score>B
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);run(*map(int,sys.argv[1:]))
