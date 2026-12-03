"""Recompute the set union of named, independently verified whole-second packets (never count subcells)."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Domains import r19
PRICES={1:[78,88],12:[100,102,112],18:[33,37,60,66,70,72,78,84,88,100]}
OWNERS={1:[66,72],18:[25,40,42,46,58]}
TREES={1:[40],2:[1,2,4,10],12:[46],18:[37,84,100]}

def compute():
    base=r19()['open_second'];sets=[{(f,h) for f,hs in d.items() for h in hs} for d in (PRICES,OWNERS,TREES)];price,owner,trees=sets
    assert price&trees=={(18,37),(18,84),(18,100)} and not owner&(price|trees)
    full={(f,h) for f,hs in base.items() for h in hs};closed=set.union(*sets);splits={(12,96),(1,70),(18,54),(18,52),(18,36),(18,50),(18,30),(1,68),(1,62),(18,21),(12,80)};assert not (splits&closed);closed|=splits;assert closed<=full
    rest=full-closed;assert len(rest)==79;assert len([1 for f,h in rest if f==1])==25
    from FirstOdd import proof
    assert proof();rest={(f,h) for f,h in rest if f!=1};assert len(rest)==54
    return {f:sorted(h for g,h in rest if g==f) for f in sorted({g for g,h in rest})}
if __name__=='__main__':print(json.dumps(compute()))
