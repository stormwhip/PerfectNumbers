"""Probe frozen forests on forced new high divisors; no historical score reuse."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'UnifiedEvening2400/B'))
from Cross import C,B,child_domain,graph,tr,old,Recheck,cache,exact_absence_bound
T=77192844961
Q={1:2270377793,4:369182413416614361459515514121,6:2894007317630785053815399944343291,16:2127431041,22:2127431041,24:2127431041}
if __name__=='__main__':
 for f in map(int,sys.argv[1:]):
  P=[(7,34),(T,f)]; q=Q[f]; arr,tail=child_domain(P,(19,),q);print(f,'q',q,'tail',tail,'live',list(arr),flush=True)
  for k,pk in reversed(list(arr.items())):
   s=C.State(pk); r,e=graph(s);a=C.Forest(s,r,e,tr['head']).lower()[0];print(f,k,len(str(a))-1,flush=True)
