"""Complete splitting on a forced row, when the globally weak alternative is restricted to few exact exponents."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EmitGraph import emitgraph

def trial(n,z,extra=(),mode='emit',head=24):
 rows,T=state_rows()[n];rr=rows+list(extra);st=C.State(rr);vs,es,ck=emitgraph(mode=='emitplus');assert z not in st.rows and z in vs and ck(z) and st.D%z==0 and (z%4!=1 or (z+1)%T);h=V(st.D,z);f=h+h%2;leaves={}
 while st.base*z**(f-h)<=B:
  temp=C.State(rr+[(z,f)])
  if temp.conflict or temp.base>B or temp.S>2*temp.X or V(temp.S,s)!=1:r=['direct',None,None]
  else:r=supported(n,[],[],extra=[*extra,(z,f)],mode=mode,refine=True,head=head)
  leaves[str(f)]=r;f+=2
 return {'pivot':z,'tail':f,'leaves':leaves,'mode':mode,'head':head}

def run(n,mode,depth=1,extra=()):
 rows,T=state_rows()[n];st=C.State(rows+list(extra));vs,es,ck=emitgraph(mode=='emitplus');roots,_=graph(st,vs,es,T);z=max(roots);r=trial(n,z,extra,mode);r['children']={}
 if depth>1:
  for k,row in r['leaves'].items():
   if row[0]=='open':r['children'][k]=run(n,mode,depth-1,(*extra,(z,int(k))))
 return r

def failed(r):return sum(failed(r['children'][k]) if k in r['children'] else int(row[0]=='open') for k,row in r['leaves'].items())
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];depth=int(sys.argv[2]);out={};names=sys.argv[3:]
 for n in names:
  r=run(n,mode,depth);left=failed(r);out[n]={'win':not left,'floor':2400 if not left else 0,'tree':r};print(n,'nodes-root',r['pivot'],'tail',r['tail'],'open',left,flush=True);(HERE/f'Split_{mode}_{depth}_{names[0].replace(",","x")}.json').write_text(json.dumps(out))
