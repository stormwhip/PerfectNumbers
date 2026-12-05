"""Repeat the credited x2 root-height exclusions. Unproved complementary heights remain open."""
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6X2Tree as T
BASE=(33,37,45,49,57,*range(36,61,2));TREES=(9,12,13,14,18,20,21,24,25,26,28,30,32,34)
def check():
 r,a=T.setup();z=[]
 for e in BASE:
  assert e in a['open'];v=T.leaf({**r,T.P:e},T.S+[T.P,e],T.BASIC);assert v['closed'];z.append(v)
 # Isolate module state and certifier registry for each independent full subtree.
 for e in TREES:
  assert e in a['open'];v=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(T.HERE/'R6X2Tree.py'),str(e)]));assert v['scope']==T.S+[T.P,e] and v['closed'];z.append(v)
 def audit(n):
  assert n['closed'];
  if 'split' not in n:return 1
  d=n['split'];assert [v['scope'] for v in n['leaves']]==[n['scope']+[d['owner'],h] for h in d['spectrum']]
  return sum(audit(v) for v in n['leaves'])
 c=sorted(v['scope'][-1] for v in z);assert len(set(c))==len(z);rem=sorted(set(a['open'])-set(c));return dict(scope=T.S,owner=T.P,tail=a['tail'],previously_closed=a['closed'],domain=a['live'],prior_open=a['open'],excluded=c,remaining=rem,closed=not rem,leaf_count=sum(audit(v) for v in z),trees=z)
if __name__=='__main__':
 v=check();print(json.dumps(v,sort_keys=True))
