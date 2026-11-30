"""Deterministic single ordinary pivot split, residue-price cuts in children."""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent));from Cells import *

def hints():
 d=json.load(gzip.open(H/'Hints7.json.gz'));return d['verts'],list(map(tuple,d['edges'])),d['ecpp']

def split(name,head,z=None,detail=False,extra=()):
 U0=E.basic();vs,es,cert=hints();seen,prime=loadbook({'ecpp':cert});ss={n:(r,l) for n,r,l in states(7)};rows,l=ss[name];rows=rows+list(extra);st=C.State(rows);rs,ed=graph(st,vs,es,l);z=z or max(rs);assert z in rs and prime(z) and (z%4!=1 or (z+1)%l);f0=C.valuation(st.D,z);X0=st.base//z**f0;out=[];open_=[];f=f0+(f0%2)
 while X0*z**f<=B:
  st1=C.State(rows+[(z,f)]);con=st1.conflict or st1.base>B or st1.S>2*st1.X or C.valuation(st1.S,349667)!=1
  if not con:
   r,e=graph(st1,vs,es,l);C.validate_forest(st1,r,e,head,prime);assert all(z1%4!=1 or (z1+1)%l for z1 in set(r)|{a for a,b in e});plain=solve(st1,r,e,head,l)
   if plain>B:out.append([f,'forest',len(str(plain))-1]);
   else:
    # All extra fixed rows are ordinary. Recompute exact incoming columns.
    w=test(st1,r,e,head,l,U0);value=min((vv[-1] for vv in w),default=9999);out.append([f,'price/cut',value]);
    if value<=2400:open_.append(f)
  else:out.append([f,'direct',None]);
  if detail:print(name,z,f,out[-1][1:],flush=True)
  f+=2
 print('SPLIT',name,z,len(out),'open',open_,flush=True);return {'cell':name,'pivot':z,'head':head,'tail':f,'out':out,'open':open_}
if __name__=='__main__':
 n=sys.argv[1];res=split(n,int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else None,True);(H/('Partial'+n.replace(',','x')+'.json')).write_text(json.dumps(res))
