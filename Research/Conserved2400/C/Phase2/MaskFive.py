"""Nested true-support certificate on the remaining (2,30) mask 5. Leaf pruning uses full ancestor confidence and one consistent sparse column dual; unused future support unconstrained."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));import PathAbundance as PA
from Support import *
ACTIVE=(3,5,11,13)
def bound(n,mode,mask,ext,truth,head=64):
 old=PA.SM
 try:
  PA.SM=(*ACTIVE,*ext);return PA.ancestry(n,mode,mask|(truth<<4),head=head)
 finally:PA.SM=old

def tree(n,mode,bit=5,ext=(),truth=0,depth=4):
 r=bound(n,mode,bit,ext,truth)
 if r[0]!='open' or depth==0:return {'r':r}
 best=None
 for z in [31,67,73,37,61,17,23,41,43,97,109,127]:
  if z in ext:continue
  kids=[bound(n,mode,bit,(*ext,z),truth|(j<<len(ext))) for j in (0,1)]
  score=(sum(k[0]!='open' for k in kids),min(k[1] if k[0]=='open' else 9999 for k in kids),sum((k[1] or 2400) for k in kids));
  if best is None or score>best[0]:best=score,z,kids
  if score[0]==2:break
 _,z,kids=best;node={'r':r,'z':z,'kids':[]}
 for j,k in enumerate(kids):
  kid={'r':k} if k[0]!='open' or depth==1 else tree(n,mode,bit,(*ext,z),truth|(j<<len(ext)),depth-1);node['kids'].append(kid)
 return node

def failed(node):return sum(failed(q) for q in node['kids']) if 'kids' in node else int(node['r'][0]=='open')
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);m=sys.argv[1];k=int(sys.argv[2]);depth=int(sys.argv[3]);tr=tree('2,30',m,k,depth=depth);(HERE/f'MaskTree230_{m}_{k}_{depth}.json').write_text(json.dumps(tr));print('left',failed(tr),'root',tr.get('z'),flush=True)
