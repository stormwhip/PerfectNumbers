"""Verify the original triple only after the full typed partition closes."""
from pathlib import Path
import json,subprocess,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))

def full():
 # Keep stock and square registries in independent, deterministic processes.
 run=lambda *a:json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',*map(str,a)]))
 p=run(HERE/'R6Certificate.py','--emit');q=run(__file__,'--square');root=[2,6,2,719850697,28];owner=278666279
 assert p['scope']==root and p['owner']==owner and p['remaining']==[2] and q['scope']==root+[owner,2]
 assert p==json.loads((HERE/'R6CertificateReceipt.json').read_bytes())
 def tree(t):
  assert t['closed']
  if 'split' not in t:return 1
  a=t['split'];ls=t['leaves'];xs=a['spectrum'];assert len(xs)==len(set(xs)) and xs==[x['scope'][-1] for x in ls] and all(x['scope']==t['scope']+[a['owner'],h] for x,h in zip(ls,xs))
  return sum(tree(x) for x in ls)
 n=tree(q);assert sorted(p['previously_closed']+p['new_excluded']+[2])==p['live']==list(range(2,51,2));assert q==json.loads((HERE/'R6SquareFinalReceipt.json').read_bytes())
 return dict(scope=root,owner=owner,old_closed=p['previously_closed'],new_closed=sorted([2,*p['new_excluded']]),square_split=q['split'],square_leaves=n,remaining=[],closed=True,new_original_exclusions=[root[2:]])
if __name__=='__main__':
 if sys.argv[1:]==['--square']:
  from R6Last import install,M
  install();print(json.dumps(M.check(),sort_keys=True))
 else:assert not sys.argv[1:];print(json.dumps(full(),sort_keys=True))
