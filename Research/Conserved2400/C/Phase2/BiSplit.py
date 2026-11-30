"""Conditional enumeration of a contested named column z by exact exponent through hmax plus a genuine lower-tail branch. Tail rows are never erased: their extra known incoming valuation (including other received rows) is charged once at their authentic source."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from Indiv import graphmode

def bounded(n,mode,mask,z,head=96):
 ps=[a for j,a in enumerate(SM) if mask>>j&1];ab=[a for a in SM if a not in ps];rows,T=state_rows()[n];st=C.State(rows,present=ps,absent=ab);assert z in ps or st.D%z==0
 if st.conflict:return {'special':'conflict'}
 lo=max(1,V(st.D,z));f=lo+lo%2;vals={};
 # Once the residual lower bound is independently sufficient, close all higher f. Evaluate this alternative with one global minimum h at z in the ordinary forest.
 for _ in range(120):
  tail=supported(n,ps,ab,mode=mode,plain=True,refine=True,head=head,floors={z:f})
  if tail[0]!='open':return {'tail':f,'tailcheck':tail,'out':vals}
  vals[str(f)]=supported(n,ps,ab,mode=mode,plain=True,refine=True,head=head,extra=[(z,f)],checkcaps=True);f+=2
 return {'tail':f,'tailcheck':['open',0,None],'out':vals}
