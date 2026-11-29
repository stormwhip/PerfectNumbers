"""Close the residual Q^2 via independently proven exclusions in its state."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Split10 import *
from fractions import Fraction
from math import prod
from VerifyForest import sig

def core():
    prefix=P+[(Q,2)]; assert child_domain(P,bad,Q)[0]['2']==prefix
    forced=[q for q in (3,11,29,2801,4733,2127431041,76561616296484810173) if C.State(prefix).D%q==0]; assert len(forced)==7
    candidates=[5,13,17,23,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]; cert=cache(Recheck(old['ecpp']|json.loads((H/'SplitChains.json').read_bytes()),old['pocklington']).prime)
    for q,h in prefix:assert cert(q)
    for q in forced+candidates: assert cert(q)
    base=prod(Fraction(sig(q,h),q**h) for q,h in prefix)
    def low(z):
        xs=forced+[z];return min(base*prod(Fraction(sig(q,1 if q==eu else 2),q**(1 if q==eu else 2)) for q in xs) for eu in [None]+[q for q in xs if q%4==1])
    banned=tuple(q for q in candidates if low(q)>2); print('forbidden additions',banned,flush=True); s=C.State(prefix,absent=banned); assert not s.conflict
    edges=json.loads((H/'GrowEdges.json').read_bytes()); head=edges['head']; assert head==192
    tr['owners'].extend(edges['owners']); r,e=transfer(s); tr['owners'][-len(edges['owners']):]=[]
    more=json.loads((H/'GrowChains.json').read_bytes()); cert=cache(Recheck(old['ecpp']|json.loads((H/'SplitChains.json').read_bytes())|more,old['pocklington']).prime)
    C.validate_forest(s,r,e,head,cert)
    a=C.Forest(s,r,e,head).lower()[0]; b=exact_absence_bound(prefix,r,e,head,s.bad,B); print('Q^2 strict bounds',len(str(a))-1,len(str(b))-1,flush=True); assert min(a,b)>B
if __name__=='__main__':core()
