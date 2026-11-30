"""True child rerooting on f=24 after the exact slim grid. Complements the grid's remaining list."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Grid import Q,R,T,FACT,ROOT,prime,child_domain,C,B,Recheck,old,cache,exact_absence_bound
from Scan import graph,tr
if __name__=='__main__':
 assert __debug__;wanted=set(map(int,sys.argv[1:]));P=[(7,34),(T,24)];oo,_=child_domain(P,(19,),Q);ck=cache(Recheck(old['ecpp'],old['pocklington']).prime)
 def check(p):return prime(p) if p in FACT[24] or p in ROOT else ck(p)
 for row in map(json.loads,Path(__file__).with_name('GridReceipt.jsonl').read_text(encoding='utf-8-sig').splitlines()):
  h=row['h'];
  if h not in wanted:continue
  vv,tt=child_domain(oo[str(h)],(19,),R);closed=[];remain=[]
  for k in row['remain']:
   pk=vv[str(k)];s=C.State(pk);r,e=graph(s);r=sorted(set(r)|{p for p in FACT[24]+ROOT if p not in s.rows and not s.D%p});e=[(p,z) for p,z in e if p not in r];hd=tr['head'];C.validate_forest(s,r,e,hd,check);a=C.Forest(s,r,e,hd).lower()[0];b=exact_absence_bound(pk,r,e,hd,s.bad,B);print('CELL',h,k,len(str(a))-1,len(str(b))-1,flush=True);(closed if min(a,b)>B else remain).append(k)
  print('ROW',h,'extra',closed,'remain',remain,flush=True)
