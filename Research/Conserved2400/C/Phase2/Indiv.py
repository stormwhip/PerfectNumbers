"""Machine-replayable remaining-individual exact exponent split trees, with nonreserved whole outputs as well as small-Q cuts."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EmitGraph import emitgraph

def graphmode(mode):return emitgraph('trace' if mode=='trace' else int(mode[4:]),'special' if mode.startswith('spec') else mode.startswith('mask'))
def sample(n,z,mode,extra=(),pres=(),absent=()):
 rows,T=state_rows()[n];rr=rows+list(extra);st=C.State(rr,present=pres,absent=absent);vs,ee,ck=graphmode(mode);assert z in vs and ck(z) and z not in st.rows and (st.D%z==0 or z in pres) and (z%4!=1 or (z+1)%T);v=V(st.D,z);h=max(v,1);f=h+h%2;leaf={};
 while st.base*z**(f-v)<=B:
  ext0=(*extra,(z,f));tmp=C.State(rr+[(z,f)],present=pres,absent=absent)
  if tmp.conflict or tmp.base>B or tmp.S>2*tmp.X or V(tmp.S,s)!=1:res=['direct',None,None]
  else:res=supported(n,pres,absent,mode=mode,refine=True,plain=True,extra=ext0)
  leaf[str(f)]=res;f+=2
 return {'pivot':z,'tail':f,'leaf':leaf,'child':{}}

def search(n,mode,depth=1,extra=(),pres=(),absent=()):
 rr=state_rows()[n][0]+list(extra);st=C.State(rr,present=pres,absent=absent);vs,es,ck=graphmode(mode);roots,_=graph(st,vs,es,state_rows()[n][1]);opts=sorted((set(roots)|set(pres))-set(st.rows),reverse=True);assert opts;z=opts[0];out=sample(n,z,mode,extra,pres,absent)
 if depth>1:
  for f,row in out['leaf'].items():
   if row[0]=='open':out['child'][f]=search(n,mode,depth-1,(*extra,(z,int(f))),pres,absent)
 return out

def validate(n,tree,mode,extra=(),pres=(),absent=()):
 out=sample(n,tree['pivot'],mode,extra,pres,absent);assert out['tail']==tree['tail'] and json.loads(json.dumps(out['leaf']))==tree['leaf'];op={f for f,row in tree['leaf'].items() if row[0]=='open'};assert op==set(tree['child'])
 for f,k in tree['child'].items():validate(n,k,mode,(*extra,(tree['pivot'],int(f))),pres,absent)

def open_count(x):return sum(open_count(x['child'][f]) if f in x['child'] else int(r[0]=='open') for f,r in x['leaf'].items())
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];depth=int(sys.argv[2]);ns=sys.argv[3:];db={};fn=HERE/f'Indiv_{mode}_{depth}_{ns[0].replace(",","x")}.json'
 for n in ns:
  tree=search(n,mode,depth);co=open_count(tree);db[n]={'mode':mode,'tree':tree,'win':co==0,'floor':2400 if co==0 else 0};fn.write_text(json.dumps(db));print(n,'open',co,flush=True)
