"""Proof / discovery common exact scope, canonical (7,12)."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from First18 import C,B,cache,H,Recheck,child_domain
from Recheck import exact_absence_bound
S=H.parents[1]/'AstraFinalAfternoon2400/Seven';Q=16148168401; T=(Q**13-1)//(Q-1)//13; L=3453283

def prefix(f,j,k):
    p=[(7,12),(Q,f)];
    if j:p.append((173 if f==42 else T,j))
    if k:p.append((L,k))
    return p

def extra_absences(P):
    if P[:3]!=prefix(12,2,0):return ()
    from VerifyForest import abgt2,sig
    assert sig(Q,12)==13*T and sig(T,2)%3==0 and sig(3,2)==13
    assert abgt2([(7,12),(3,2),(5,1)]) and abgt2([(7,12),(11,2),(3,4),(13,1)]) and abgt2([(7,12),(11,2),(3,2),(13,2)])
    return (5,11)

def replay(f,j,k):
    assert __debug__; nm=f'{f}-{j}-{k}'; P=prefix(f,j,k);d=json.loads(gzip.decompress((H/f'Seven-{nm}.json.gz').read_bytes()));absent=tuple(d.get('absent',()));assert absent in [(),extra_absences(P)];s=C.State(P,absent=absent);r,e,h=d['roots'],d['edges'],d['head'];ck=cache(Recheck(d['ecpp'],{}).prime);assert d['prefix']==[list(t) for t in P] and s.bad==(19,)+absent and not s.conflict and all(ck(q) for q,h in P);assert all(str(h) in child_domain(P[:i],s.bad,q)[0] for i,(q,h) in enumerate(P) if i);C.validate_forest(s,r,e,h,ck);a=C.Forest(s,r,e,h).lower()[0];b=exact_absence_bound(P,r,e,h,s.bad,B);assert min(a,b)>B;print(nm,len(r),len(e),'floor',len(str(a))-1,len(str(b))-1,flush=True)
if __name__=='__main__':replay(*map(int,sys.argv[1:]))
