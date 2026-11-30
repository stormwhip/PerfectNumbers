"""Try donor graphs and h=96 without borrowing any donor numerical score."""
import sys,gzip,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Mask import *
import Cross
if __name__=='__main__':
 assert __debug__;f,k=map(int,sys.argv[1:3]);pk=child_domain([(7,34),(T,f)],(19,),Q[f])[0][str(k)];trees=[(a['f'],a['tree']) for a in old['records']];
 for tag,tree in sorted(trees,key=lambda pair:-len(pair[1]['owners'])):
  Cross.tr=tree;s=C.State(pk,absent=mask(pk));r,e=Cross.graph(s);r=sorted(set(r)|{p for p in FACT[f]+ROOT+SMALL if p not in s.rows and not s.D%p});e=[(p,z) for p,z in e if p not in r];h=96;C.validate_forest(s,r,e,h,check);a=C.Forest(s,r,e,h).lower()[0];print(f,k,tag,len(str(a))-1,flush=True)
  if a>B:
   b=exact_absence_bound(pk,r,e,h,s.bad,B);assert b>B;print('WIN',tag,len(str(b))-1,flush=True);break
