"""Exact scalar dual enrichment on a fixed forest: transfer a certified fraction of a named column to all emitters, allowing cycles."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Batch import *

def quota(n,weights,den=2,head=24,mode='layer'):
 rows,T=state_rows()[n];st=C.State(rows);vs,edges,ck=inputs(mode);rs,ed=graph(st,vs,edges,T);C.validate_forest(st,rs,ed,head,ck);labels=set(rs)|{a for a,b in ed};assert all(z%4!=1 or (z+1)%T for z in labels);assert set(weights)<=labels and all(0<w<den for w in weights.values());kids=defaultdict(list)
 for a,b in ed:kids[b].append(a)
 pool=prod(st.rows)*prod(labels);opts=min_multiplier(st,E.basic(),rs,ed,head,T)
 if not opts:return (B+1)**den,None
 cuts=[(T*p**a*t**b,a,b) for a,b in opts];Q=min(2*m-1 for m,a,b in cuts);fixed=prod(z**(w*V(st.S,z)) for z,w in weights.items());
 @cache
 def node(z,h):
  f=h+h%2;best=B**den+1;power=den-weights.get(z,0)
  for _ in range(head):
   basal=z**(f*power)
   if basal>=best:break
   y=sig(z,f);u,v,ok=vm(z,f)
   if ok:
    ext=prod(b for d,a in blocks(z,f) if (b:=strip_block(a,pool))<Q);cost=basal*ext**den*prod(a**(w*V(y,a)) for a,w in weights.items() if y%a==0)*prod(node(j,V(y,j)) for j in kids[z] if y%j==0);best=min(best,cost)
   f+=2
  return min(best,z**(f*power))
 forest=prod(node(z,V(st.D,z)) for z in rs)*fixed
 w,c=min((forest*(st.X*(2*m-1)*prod(reserve(z,f,pool,m) for z,f in rows))**den,(a,b)) for m,a,b in cuts);return w,c

def search(names):
 arr={};
 for n in names:
  st=C.State(state_rows()[n][0]);rs,ed=graph(st,*inputs('layer')[:2],state_rows()[n][1]);zset=set(rs)|{a for a,b in ed};best=None
  for weights in [{z:1} for z in (3,5,11,13,31,37,61,7,43,67,97,109) if z in zset]+[{z:1 for z in (3,13,31) if z in zset}]:
   a,c=quota(n,weights);val=(len(str(a))-1)//2
   if best is None or a>best[0]:best=(a,weights,c)
   if a>B**2:break
  if best:arr[n]=[best[1],(len(str(best[0]))-1)//2,best[2],best[0]>B**2];print(n,arr[n],flush=True)
 return arr
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);r=search(sys.argv[1:]);(H/'QuotaRank.json').write_text(json.dumps(r))
