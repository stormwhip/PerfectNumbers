"""Cross-key owner-bank transfer: replay highest still direct-compatible valuations.
For each new state seed roots by all certified bank vertices dividing its D, then
retain reachable one-parent descendants; no imported source-state bounds.
"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Split10 import H,inputs,C,B,child_domain,Recheck,cache,exact_absence_bound
old,_=inputs(); tr=next(x['tree'] for x in old['records'] if x['f']==78)

def graph(s):
    free=(set(tr['roots'])|{q for q,z in tr['owners']})-set(s.rows)-set(s.bad)
    roots=sorted(q for q in free if s.D%q==0); seen=set(roots); children={}; stack=roots.copy(); e=[]
    for q,z in tr['owners']:children.setdefault(z,[]).append(q)
    while stack:
        z=stack.pop()
        for q in children.get(z,[]):
            if q not in seen and q in free:seen.add(q); stack.append(q); e.append((q,z))
    return roots,e

def main():
    assert __debug__; ck=cache(Recheck(old['ecpp'],old['pocklington']).prime)
    for a,q in [(4,2801),(6,4733),(24,31280679788951)]:
        sub,tail=child_domain([(7,a)],(19,),q); assert ck(q); vals=sorted(map(int,sub)); print('KEY',a,'pivot',q,'direct',len(vals),'tail',tail,flush=True)
        close=[]
        for f in vals[-8:]:
            rows=sub[str(f)]; s=C.State(rows); assert not s.conflict and s.bad==(19,); r,e=graph(s); C.validate_forest(s,r,e,tr['head'],ck); m=C.Forest(s,r,e,tr['head']).lower()[0]; n=exact_absence_bound(rows,r,e,tr['head'],s.bad,B); yes=min(m,n)>B; print(f,len(r),len(e),len(str(m))-1,len(str(n))-1,yes,flush=True)
            if yes:close.append(f)
        print('CLOSED BY THIS PACKET',a,close,'UNCLAIMED',sorted(set(vals)-set(close)),flush=True)
if __name__=='__main__':main()
