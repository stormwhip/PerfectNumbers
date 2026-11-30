"""Explicit fourth coordinate after f=4, picking a true certified factor of Q^h output; records expected all direct valuations and strict naked tail."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure();f,h,p=map(int,sys.argv[1:4]);q=A.Q[f] if f!=24 else A.Q[4];op,_=A.child_domain([(7,34),(A.T,f)],(19,),q);parent=op[str(h)];assert A.check(p) and not A.C.State(parent).D%p;rows,t=A.child_domain(parent,(19,),p);print('PART',f,h,p,list(rows),t,flush=True)
 for k,pk in rows.items():print('CELL',f,h,k,A.calc(f,int(k),pk),flush=True)
