"""Stronger, bounded search for proof trees; standalone admission via Root31Leaves.audit only."""
from pathlib import Path
import sys,json,time
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import Root31Leaves as A
from Root31Leaves import classify,branch,rough,candidates,B,hs,prime,ps,prod,val,sigma
from functools import cache
@cache
def decide(P):return classify(P)
# Search any extra depth within budget; exhaustion = OPEN. Limit candidate factors below 2^64. Split rows by measured number of live children; alternatives nonuniform.
def find(P,row,depth,fuel):
 if row is None:return 1
 if depth<=0 or fuel[0]<=0:return 0
 fuel[0]-=1; rr=sorted(row[4],reverse=True);opts=[]
 for p in rr[:6]:
  leaf=[]
  for e in branch(row,p):
   Q=P+((p,e),);v=decide(Q)
   if v is not None:
    leaf.append((e,v));
    if len(leaf)>9 or (depth==1):break
  else:
   if not leaf:return [p,[]]
   opts.append((len(leaf),p,leaf))
 for n,p,leaf in sorted(opts,key=lambda x:(x[0],-x[1])):
  tree=[]
  for e,v in sorted(leaf,key=lambda item:item[1][-1]):
   z=find(P+((p,e),),v,depth-1,fuel)
   if not z:break
   tree.append([e,z])
  else:return [p,sorted(tree)]
 return 0
def go():
 d=json.loads((HERE/'Root31Leaves.json').read_bytes());res={};t=time.time()
 for h in hs:
  if h in (172,280):continue
  p=max(rough(h)[2]);table={}
  for e,L,D in candidates(h)[0]:
   if str(e) in d[str(h)]:continue
   P=((31,2),(331,h),(p,e));a=decide(P)
   if a is None:continue
   digits=len(str(a[-1]))-1
   if h==192 and digits<2200 or digits<1700:continue
   v=find(P,a,9,[180]);decide.cache_clear()
   if v:table[str(e)]=v;print('win',h,e,flush=True)
  res[str(h)]=table;print(h,len(table),time.time()-t,flush=True)
 (HERE/'Root31Upgrade.json').write_text(json.dumps(res,separators=(',',':'))+'\n',encoding='utf8')
if __name__=='__main__':
 assert __debug__
 if '--save' in sys.argv:go()
 else:
  d=json.loads((HERE/'Root31Upgrade.json').read_bytes());z=0
  for h,t in d.items():
   p=max(rough(int(h))[2]);ds={e for e,_,_ in candidates(int(h))[0]}
   for e,tree in t.items():
    e=int(e);assert e in ds;P=((31,2),(331,int(h)),(p,e));A.audit(P,classify(P),tree);z+=1
  print('upgrade verified',z)
