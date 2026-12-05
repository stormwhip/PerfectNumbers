"""Replay cuts on the authentic owner axis of original x28; no global edits."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));import X4JointPrices as K
from Close22 import close_leaf,exact_split
from H26 import O,R,E,registry
P=278666279
H=(181,499,15901,38167,38239,418699,59,14475931,197429797,65263109,P)
def setup():
 z=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6Parent.py'),'2','28']));r=dict(z['rows']);s=z['scope'];assert z['bans']==[5] and z['seven_implies_v3_two'] and s==[2,6,2,719850697,28];reg=registry(());O.owner_registry=lambda:reg
 assert all(reg(q) for q in H);ref='833c425dfa1691c4cd1d1feb01ad6a01c9b0c41a:Research/P19I00009/LocalFrontier.json';assert subprocess.check_output(['git','-C',str(HERE),'rev-parse',ref]).strip()==b'22f0b5f55577fa80ca9c9edff431c8649aa84c73';f=json.loads(subprocess.check_output(['git','-C',str(HERE),'cat-file','blob',ref]));rec=f['refined_cells']['2,6']['nested']['scopes']['2,719850697,28'];ax,=rec['partitions'];sp=exact_split(r,P,ax['live']);assert sp['first_unaffordable']==ax['tail'] and ax['scope']==s and ax['owner']==P and ax['open']==rec['remaining']==list(range(2,43,2));return r,s,ax
if __name__=='__main__':
 r,s,ax=setup()
 for e in reversed(ax['open']):
  try:v=close_leaf({**r,P:e},s+[P,e],H)
  except AssertionError as err:
   if err.args!=(('open_leaf',s+[P,e]),):raise
   v={'height':e,'closed':False}
  print(json.dumps(v),flush=True)
