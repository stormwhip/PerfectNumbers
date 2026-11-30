"""Exact two- and three-column tests on archived root-19 and root-7 real prefixes."""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent));from Cut import *

def go(p,n):
 ss={n:(r,l) for n,r,l in states(p)};rows,l=ss[n];st=C.State(rows);vs,es,cert=donor(p)
 if p==19:
  d=json.load(gzip.open(U/'A/PackedEven432.json.gz'));t=d['nodes'][str(rows[1][1])];
  for z,f in rows[2:]:t=t['cases'][str(f)]
  t=d['trees'][t['tree']];rs=t['roots'];ed=t['edges'];head=64
 else:rs,ed=graph(st,vs,es,l);head=64
 seen,prime=loadbook({'ecpp':cert});C.validate_forest(st,rs,ed,head,prime);candidates=set(rs)|{a for a,b in ed};zs=[u for u in [3,7,13,19,31,37,43,61,127] if u in candidates][:3];assert len(zs)>=2;arr=[]
 for style in [[],zs[:1],zs[:2],zs]:
  y=solve(st,rs,ed,head,l,2,{z:1 for z in style});v=isqrt(y);arr.append([style,len(str(v))-1]);print(n,style,len(str(v))-1,flush=True)
 return arr
if __name__=='__main__':
 a={};
 for p,n in [(19,'6:2,2,26'),(19,'16:1,2'),(7,'6,50'),(7,'44,24')]:a[f'{p}/{n}']=go(p,n)
 assert [[v for _,v in table] for table in a.values()]==[[2314,2314,2315,2315],[2147,2149,2151,2153],[2089,2087,2088,2083],[2069,2069,2071,2064]]
