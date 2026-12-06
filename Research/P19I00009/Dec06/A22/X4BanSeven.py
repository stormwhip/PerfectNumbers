"""Reprove the exact X4 sextic-local ban on 7, without repricing a sibling."""
import json,sys
from math import prod
from pathlib import Path
A=Path(__file__).resolve().parents[2]/'Continuation'/'A'
sys.path.insert(0,str(A))
from X4SexticGrid import problem,split,T,FIXED,Q,classes,ratio,sigma,registry

def work():
    p,_,B,st,a=problem(4);_,st,c=next(v for v in split(B,st,a,p) if v[0]==6)
    assert c.d%Q==0 and registry()(Q) and sigma(p,6)%Q==0
    n=tuple(sorted(q for q in set(FIXED[4])|{Q}|set(T.O.primes(3000)) if c.d%q==0))
    t=classes(B,st,c,n,{5});assert 7 not in n and 7 not in dict(st.exact) and t
    assert all(v*ratio(7,2)>2 for _,(v,J) in t.items())
    return dict(scope=[2,6,2,719850697,4,p,6],bans=[5,7])

if __name__=='__main__':print(json.dumps(work()))
