"""Retained f=24 rows only: explicit (Q,R) pairs, original remainder, not Cartesian."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from AllHeads import *
G=Path(__file__).resolve().parents[2]/'JointFrontier2400/Agents/D/GridReceipt.jsonl'
if __name__=='__main__':
 assert __debug__;q=Q[4];r=Q[24];assert prime(q) and prime(r) and sig(T,24)%q==0;FACT[24]=sorted(set(FACT[24]+FACT[4]));op,tt=child_domain([(7,34),(T,24)],(19,),q)
 for l in G.read_text(encoding='utf-8-sig').splitlines():
  row=json.loads(l);k=row['h']
  if k not in map(int,sys.argv[1:]):continue
  oo,tail=child_domain(op[str(k)],(19,),r);assert tail==row['tail'] and len(oo)==row['direct'];todo=[]
  for j in row['remain']:
   pk=oo[str(j)];
   if over(pk):print('CELL',k,j,'abundance',flush=True)
   else:todo.append((j,pk))
  for j,pk in reversed(todo):print('CELL',k,j,calc(24,k,pk),flush=True)
