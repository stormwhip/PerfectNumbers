"""Two-pivot experiments, all surviving leaves retained."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from SplitCell import *
def walk(n,extra=(),depth=2):
 rows,T=state_rows()[n];st=C.State(rows+list(extra));rs,ed=graph(st,*inputs('layer')[:2],T);z=max(rs,default=0)
 if not z:return None
 root=split(n,z,extra=extra);root['child']={}
 if depth>1:
  for f,g,co,k in root['leaves']:
   if not k:root['child'][str(f)]=walk(n,(*extra,(z,f)),depth-1)
 return root

def openleaf(tree,path=()):
 if tree is None:yield path;return
 for f,g,co,k in tree['leaves']:
  if not k:yield from openleaf(tree['child'].get(str(f)),(*path,(tree['pivot'],f)))
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0)
 for arg in sys.argv[1:]:
  n,_,depth=arg.partition(':');tree=walk(n,depth=int(depth or 2));print(n,'left',list(openleaf(tree)),flush=True);(H/('Tree'+n.replace(',','x')+'.json')).write_text(json.dumps(tree))
