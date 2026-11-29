"""Portable offline verifier of the conditional 96458743^22 component exclusion."""
import sys,json,gzip
from fractions import Fraction as F
from pathlib import Path
from math import prod,gcd,isqrt
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[2];sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'))
from Recheck import C,B,Recheck,child_domain,exact_absence_bound
P=[(19,276),(1176672733,2),(3301,2),(74149,2),(96458743,22)];Z=400067671

def s(p,h):return (p**(h+1)-1)//(p-1)
def valuation(m,p):
    n=0
    while m%p==0:m//=p;n+=1
    return n

def derive(rows,roots):
    fixed=dict(rows); v=prod(F(s(p,h),p**h) for p,h in rows);emit=prod(s(p,h)//(2 if h%2 else 1) for p,h in rows)
    def over(extra):
        D={p:valuation(emit,p) for p in roots};assert all(a>0 for a in D.values())
        if extra:D[extra]=max(1,D.get(extra,0))
        for q in [None]+([] if any(h%2 for p,h in rows) else [p for p in D if p%4==1]):
            w=v
            for p,b in D.items():
                h=b+((1-b)%4 if p==q else b%2);w*=F(s(p,h),p**h)
            if w<=2:return False
        return True
    if over(None):return None
    return [p for p in range(3,300,2) if p not in fixed and p not in roots and all(p%k for k in range(2,isqrt(p)+1)) and over(p)]

def reroot(d,S):
    V=set(d['roots'])|{p for p,z in d['owners']};roots=sorted(p for p in V if p not in S.rows and S.D%p==0);seen=set(roots);todo=roots.copy();kids={};edges=[]
    for p,z in d['owners']:kids.setdefault(z,[]).append(p)
    while todo:
        z=todo.pop()
        for p in kids.get(z,[]):
            if p not in seen and p not in S.rows:todo.append(p);seen.add(p);edges.append((p,z))
    return roots,edges

def run():
    ck=cache(Recheck(json.load(gzip.open(H/'Book.json.gz')),{}).prime);assert all(ck(p) for p,h in P) and ck(Z)
    for k in range(1,len(P)):assert str(P[k][1]) in child_domain(P[:k],(),P[k][0])[0]
    cases,tail=child_domain(P,(),Z);print(len(cases),tail,flush=True);assert len(cases)==38
    base=json.loads((H/'r.json').read_bytes());floors=[]
    for f,rows in cases.items():
        st=C.State(rows);d=base
        if f in ('30','46'):
            d=json.loads((H/f'r-{f}.json').read_bytes()); roots=d['roots'];ed=list(map(tuple,d['owners']));assert list(map(tuple,d['rows']))==rows
        else:roots,ed=reroot(d,st)
        assert all(ck(q) for q in roots)
        bad=derive(rows,roots)
        if bad is None:print(f,'abundant',flush=True);continue
        state=C.State(rows,absent=bad)
        if state.conflict:print(f,'fixed conflict',flush=True);continue
        # Absent vertices are not paid: if one is active it would be an additional valid cutoff. Drop the whole absent subtree conservatively.
        kids={}
        for q,z in ed:kids.setdefault(z,[]).append(q)
        stack=roots.copy();edges=[]
        while stack:
            z=stack.pop()
            for q in kids.get(z,[]):
                if q not in bad:edges.append((q,z));stack.append(q)
        C.validate_forest(state,roots,edges,d['head'],ck)
        a=C.Forest(state,roots,edges,d['head']).lower()[0];b=exact_absence_bound(rows,roots,edges,d['head'],bad,B)
        print(f,len(str(a))-1,len(str(b))-1,flush=True);assert min(a,b)>B,(f,a,b)
        floors.append(len(str(min(a,b)))-1)
    print('PASS scoped bad component',P,'active floors',min(floors),flush=True)
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);run()
