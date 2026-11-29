"""Replay the partial partition under the first of the original 19,222 endpoints."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from Nineteen import *
from math import prod

def setup(row):
    target=packet['branches'][row-1].copy(); tr.clear();tr.update(target); P[:]=list(map(tuple,tr['prefix'])); seed=json.loads((H/f'FrozenSeed{row}.json').read_bytes());tr['roots']=tr['roots']+seed['roots'];assert all(C.State(P).D%q==0 for q in tr['roots']);return seed

def replay():
    assert __debug__;row=int(sys.argv[1]) if len(sys.argv)>1 else 1; seed=setup(row); Q=max(tr['roots']); domain,tail=child_domain(P,(),Q); edges=tr['owners']+seed['add']; cc=cache(Recheck(packet['ecpp']|json.loads((H/f'FrozenChains{row}.json').read_bytes()),{}).prime); assert all(cc(q) for q,h in P) and cc(Q); assert all(str(h) in child_domain(P[:i],(),q)[0] for i,(q,h) in enumerate(P) if i); print('row,pivot,domain,tail',row,Q,list(domain),tail,flush=True); closed=[]; rem=[]
    for k,p in domain.items():
        s=C.State(p);rt,es=graft(s,edges); assert not s.conflict and not s.bad; C.validate_forest(s,rt,es,seed['head'],cc);a=C.Forest(s,rt,es,seed['head']).lower()[0]; b=exact_absence_bound(p,rt,es,seed['head'],(),B);print('scope',k,'floors',len(str(a))-1,len(str(b))-1,flush=True);(closed if min(a,b)>B else rem).append(int(k))
    print('row',row,'closed=',closed,'OPEN=',rem,flush=True)
if __name__=='__main__':replay()
