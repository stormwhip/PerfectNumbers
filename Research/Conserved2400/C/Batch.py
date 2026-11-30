"""Reusable batch: expose certified coordinate factors and reserve the common Euler across ALL linear supply slices using prefix strips."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Grid import *
from Cells import min_multiplier
from Explore import strip_block
@cache
def inputs(rich):
 vs=set(VS)|set(json.loads((H/'Trial.json').read_bytes()))|set(json.loads((H/'Seeds.json').read_bytes()));edges=ES;proof={}
 if rich:
  pack=json.loads((H/'More.json').read_bytes());vs.update(pack['verts']);edges=sorted(set(ES)|set(map(tuple,pack['edges'])));proof=pack['pock']
 if rich in ('layer','plus'):
  layer=list(map(tuple,json.loads((H/'Layer.json').read_bytes())));vs.update(a for a,b in layer);edges=sorted(set(edges)|set(layer))
 big=None
 if rich=='plus':
  from Plus import checkplus,Z
  big=checkplus(prime);vs.add(big);edges=sorted(set(edges)|{(big,Z)})
 @cache
 def check(z):
  if z==big:return True
  if z<2**64 or str(z) in CERT:return prime(z)
  assert str(z) in proof;parts=proof[str(z)];ds=set();F=1
  for a,h,w in parts:
   assert type(a)==type(h)==type(w)==int and 2<=a<z and h>0 and a not in ds and (a==2 or check(a));ds.add(a);F*=a**h;assert pow(w,z-1,z)==1 and gcd(pow(w,(z-1)//a,z)-1,z)==1
  assert (z-1)%F==0 and F**2>z;return True
 return sorted(vs),edges,check

def batch(n,head=24,rich=False,profile=False,extra=()):
 rows,T=state_rows()[n];rows=rows+list(extra);st=C.State(rows);vs,edges,check=inputs(rich);rs,ed=graph(st,vs,edges,T);C.validate_forest(st,rs,ed,head,check);labels=set(rs)|{a for a,b in ed};assert all(z%4!=1 or (z+1)%T for z in labels);kids=defaultdict(list)
 for a,b in ed:kids[b].append(a)
 pool=prod(st.rows)*prod(labels);opts=min_multiplier(st,E.basic(),rs,ed,head,T)
 if not opts:return B+1,None
 cuts=[(T*p**a*t**b,a,b) for a,b in opts];m0=min(m for m,a,b in cuts);Q=2*m0-1
 @cache
 def node(z,h,cut):
  f=h+h%2;best=B+1
  for _ in range(head):
   if z**f>=best:break
   y=sig(z,f);u,v,ok=vm(z,f)
   if ok:
    ext=prod(b for d,w in blocks(z,f) if (b:=strip_block(w,pool))<cut);cost=z**f*ext*prod(node(j,V(y,j),cut) for j in kids[z] if y%j==0);best=min(best,cost)
   f+=2
  return min(best,z**f)
 @cache
 def forest(cut):return st.X*prod(node(z,V(st.D,z),cut) for z in rs)
 w,co=min((forest(max(Q,1<<(((2*m-1).bit_length()-1)//64*64)) if profile else Q)*(2*m-1)*prod(reserve(z,f,pool,m) for z,f in rows),(a,b)) for m,a,b in cuts);return w,co

def main():
 assert __debug__;sys.set_int_max_str_digits(0);rich=('layer' if '--layer' in sys.argv else '--rich' in sys.argv);names=[s for s in sys.argv[1:] if s not in ('--rich','--layer')] or list(state_rows());res={}
 for n in names:
  w,co=batch(n,rich=rich);res[n]=[len(str(w))-1,co,w>B];print(n,res[n],flush=True) if w>B or len(names)<40 else None
 if len(names)==538:(H/('LayerRank.json' if rich=='layer' else 'RichRank.json' if rich else 'BatchRank.json')).write_text(json.dumps(res));print('complete',sum(v[-1] for v in res.values()),flush=True)
if __name__=='__main__':main()
