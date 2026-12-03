"""Use independent split, odd-exponent topup and many-target enumerator at each node."""
from pathlib import Path
from math import prod,gcd
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Owners import T,S,B,reg,ROOT,vp;from Domains import split;from Many import check

def run(f,h):
 base=[(19,30),(T,f),(S[f],h)];path=ROOT/f'LeadCells/JointSplits/F{f}_{h}.json';stack=[(base,json.loads(path.read_bytes()))];count=[0,0,0];prices=[]
 while stack:
  rows,node=stack.pop();X=prod(p**e for p,e in rows);out=prod((p**(e+1)-1)//(p-1) for p,e in rows);odd=out//(out&-out);D=odd//gcd(X,odd);mode,*v=node
  if mode=='split':
   p,children=v;assert reg(p);hs,tail=split(rows,p);assert set(map(int,children))==set(hs);stack.extend((rows+[(p,e)],children[str(e)]) for e in hs);count[0]+=1
  elif mode=='odd':
   ss,=v;assert len(set(ss))==len(ss) and all(reg(s) and vp(D,s)%2 for s in ss);free=[1] if any(e%2 for _,e in rows) else [1,*[s for s in ss if s%4==1]];assert all(X*D*prod(ss)>B*t for t in free);count[1]+=1
  else:
   assert mode=='cost';ts,hs=v;assert all(reg(s) and D%s==0 for s in hs);prices.append(check(None,None,None,ts,hs,override=rows));count[2]+=1
 print('PASS joint',f,h,count,min(prices),flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:run(*map(int,arg.split(':')))
