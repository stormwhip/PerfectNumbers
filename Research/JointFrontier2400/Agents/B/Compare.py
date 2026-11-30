"""Compare the archived forest with a cut on the very same graph/exponent head."""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent));from Cut import *

def paired(p):
 vs,edges,cert=donor(p);seen,prime=loadbook({'ecpp':cert});pk=json.load(gzip.open(U/'A/PackedEven432.json.gz')) if p==19 else None;arr=[]
 for n,rows,l in states(p):
  if p==7 and n not in ('6,50','44,24','44,20','22,38','4,50'):continue
  st=C.State(rows)
  if p==19:
   nd=pk['nodes'][str(rows[1][1])];
   for z,h in rows[2:]:assert nd['p']==z;nd=nd['cases'][str(h)]
   tr=pk['trees'][nd['tree']];rs=tr['roots'];ed=tr['edges'];head=tr['head'];assert rows==list(map(tuple,tr['prefix']));assert all(prime(z) for z,h in rows)
  else:rs,ed=graph(st,vs,edges,l);head=64
  C.validate_forest(st,rs,ed,head,prime);assert p==19 or all(z%4!=1 or (z+1)%l for z in set(rs)|{a for a,b in ed});st.fixed_euler|=(p==7);old=C.Forest(st,rs,ed,head).lower()[0];new=solve(st,rs,ed,head,l);assert (p!=19 or len(str(old))-1==tr['floor']);print(p,n,'old/new',len(str(old))-1,len(str(new))-1,flush=True);arr.append([n,len(str(old))-1,len(str(new))-1]);
 return arr
if __name__=='__main__':
 p=int(sys.argv[1]);(H/f'Compare{p}.json').write_text(json.dumps(paired(p)))
