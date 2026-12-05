"""Typed, local x28 certificate. Default: verify checked-in receipt; --emit: print it."""
import sys,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));from R6Lower import *
from R6Split import split_check
from R6Euler import check as euler

def check():
 r,s,ax=setup(); old=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6RootAxisCuts.py'),'2','28']));assert old['scope']==s and old['split']['spectrum']==ax['live'] and old['excluded']==ax['closed'] and all(v['closed'] for v in old['leaves'])
 leaves=[]
 for e in (4,8,10,14):
  v=split_check(e)
  if e==4 and not v['closed']:
   one,=[x for x in v['leaves'] if not x['closed']];kid=euler();assert one['scope']==kid['scope'] and kid['closed'];one.update(kid);v['closed']=True
  assert v['closed'] and v['scope']==s+[P,e];leaves.append(v)
 import R6Finish as F
 import R6Sextic as S6
 for e in (6,12):
  v=F.check(e)
  if e==6 and not v['closed']:
   kid,=[k for k in v['leaves'] if not k['closed']];one,=[k for k in kid['leaves'] if not k['closed']];z=S6.check();assert z['closed'] and one['scope']==z['scope'];one.update(z);kid['closed']=True;v['closed']=True
  assert v['closed'] and v['scope']==s+[P,e];leaves.append(v)
 for e in range(16,43,2):
  v=close_leaf({**r,P:e},s+[P,e],H);assert v['closed'];leaves.append(v)
 cut=sorted(v['scope'][-1] for v in leaves);assert len(cut)==len(set(cut)) and set(cut)<=set(ax['open']);rem=sorted(set(ax['open'])-set(cut))
 return dict(scope=s,owner=P,live=ax['live'],previously_closed=ax['closed'],new_excluded=cut,remaining=rem,closed=not rem,leaves=leaves)
if __name__=='__main__':
 v=check();raw=json.dumps(v,sort_keys=True);p=HERE/'R6CertificateReceipt.json'
 if sys.argv[1:]==['--emit']:print(raw)
 else:assert not sys.argv[1:] and v==json.loads(p.read_bytes());print(json.dumps({k:t for k,t in v.items() if k!='leaves'}))
