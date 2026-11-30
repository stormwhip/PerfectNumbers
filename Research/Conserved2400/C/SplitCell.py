"""Strict complete subdivision on ONE required ordinary root. All even exponents through the true monotone budget tail."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Batch import *

def split(n,z,head=24,extra=()):
 rows,T=state_rows()[n];rows=rows+list(extra);st=C.State(rows);vs,es,check=inputs('layer');assert z in vs and st.D%z==0 and check(z) and (z%4!=1 or (z+1)%T);h=V(st.D,z);f=h+h%2;out=[]
 while st.base*z**(f-h)<=B:
  tmp=C.State(rows+[(z,f)]);
  if tmp.conflict or tmp.base>B or tmp.S>2*tmp.X or V(tmp.S,s)!=1:w,co=B+1,'direct'
  else:w,co=batch(n,head=head,rich='layer',profile=True,extra=[*extra,(z,f)])
  out.append([f,len(str(w))-1,co,w>B]);f+=2
 return {'cell':n,'pivot':z,'head':head,'tail':f,'leaves':out}
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0)
 for arg in sys.argv[1:]:
  n,sep,z=arg.partition(':');z=int(z) if sep else max(z for z in inputs('layer')[0] if C.State(state_rows()[n][0]).D%z==0);a=split(n,z);print(n,z,'tail',a['tail'],'left',[(f,g) for f,g,c,k in a['leaves'] if not k],flush=True);(H/('Split'+n.replace(',','x')+'.json')).write_text(json.dumps(a))
