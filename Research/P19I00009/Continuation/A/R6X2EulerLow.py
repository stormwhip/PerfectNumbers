"""Transport shared authenticated factors across the remaining Euler-once fibers."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2EulerFinal import *
F6=1947938000892087375788931838636011679173981801607
F10=516799635357772419014291753326345995377785992795221
F18=8432294693707478051;F22=1003903830183227

def replay():
 r,a,h,g=state();prior=json.loads((HERE/'R6X2EulerFinalReceipt.json').read_bytes());assert prior['scope']==S+[P,1] and prior['remaining']==[2,4,6,8,10,14,18,20,22];r[P]=1;s=S+[P,1];ax=exact_split(r,Q,E.split(r,Q));assert ax==prior['split'];bank={}
 for f in ['R6X2EulerChains.json','R6X2EulerLowChains.json']:bank.update(json.loads((HERE/f).read_bytes()))
 ec=PrimeRegistry(bank);rg=O.owner_registry();assert all(ec(int(q)) for q in bank);O.owner_registry=lambda:lambda q:ec(q) if str(q) in bank else rg(q);h=tuple(sorted(set(h)|set(map(int,bank))|{1105501276557608401,202327,36547563103,99958369417,525731,3547,529819,4617643,78364721075406503,13187,F18,631,3137,10342949,198844829,14518410817,F22,1084774541777,12504917,12457,5231,16317581261}));assert all(O.owner_registry()(q) for q in h)
 roots={6:F6,10:F10,18:F18,20:F6,22:F22};subs={(6,2):49933080476839088415013719254058228422664169,(6,4):525731,(10,2):7344566312788233798514103325327154144573265604727,(18,2):54904257375622113396390545341099,(18,6):133675676001766064993759837536109810824132987021710696974551,(20,2):49933080476839088415013719254058228422664169,(22,2):726816654568046207677,(22,4):11899478827314953647726387611753457303087408291};out=[]
 def visit(w,t,path):
  v=cheap(w,t,h)
  if v:return v
  q=roots.get(path[0]) if len(path)==1 else subs.get(path)
  if not q:return leaf(w,t,h)
  a=exact_split(w,q,E.split(w,q));ls=[]
  for j in a['spectrum']:
   v=visit({**w,q:j},t+[q,j],path+(j,));ls.append(v);print(path+(j,),v['closed'],file=sys.stderr,flush=True)
  return dict(scope=t,split=a,leaves=ls,closed=all(x['closed'] for x in ls))
 for e in (10,18,20,22,6):
  assert e in prior['remaining'];v=visit({**r,Q:e},s+[Q,e],(e,));out.append(v)
 cut=[x['scope'][-1] for x in out if x['closed']];return dict(scope=s,owner=Q,prior=prior['remaining'],excluded=sorted(cut),remaining=sorted(set(prior['remaining'])-set(cut)),trees=out)
if __name__=='__main__':print(json.dumps(replay(),sort_keys=True))
