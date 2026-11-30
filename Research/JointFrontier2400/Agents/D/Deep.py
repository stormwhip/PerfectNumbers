"""Replay the full donation (only for selected middle children, not a complete first)."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Scan import T,Q,graph,tr,old,Recheck,cache,C,B,child_domain,exact_absence_bound
from Leaf import prime,FACT,ROOT
from functools import lru_cache
@cache
def lookup(p):return Recheck(old['ecpp'],old['pocklington']).prime(p)
def run(f,ks):
 q=Q[f]; assert prime(q);P=[(7,34),(T,f)];sub,tail=child_domain(P,(19,),q)
 for k in ks:
  P3=sub[str(k)];s=C.State(P3);assert not s.conflict and s.bad==(19,);r,e=graph(s);r=sorted(set(r)|{p for p in FACT[f]+ROOT if p not in s.rows and not s.D%p});e=[(p,z) for p,z in e if p not in r]; h=tr['head'];
  def ck(p):return prime(p) if p in FACT[f] or p in ROOT else lookup(p)
  C.validate_forest(s,r,e,h,ck);a=C.Forest(s,r,e,h).lower()[0];b=exact_absence_bound(P3,r,e,h,s.bad,B);print('LEAF',f,k,len(r),len(e),len(str(a))-1,len(str(b))-1,min(a,b)>B,flush=True);assert min(a,b)>B
if __name__=='__main__':
 assert __debug__;f,*vals=map(int,sys.argv[1:]);run(f,vals)
