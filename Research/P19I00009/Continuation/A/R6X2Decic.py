"""Close x2's previously open root height ten by a six-target carrier at its difficult suffix."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6X2CarrierFast as F
M=F.M;T=M.T

def check():
 M.install();F.install();r,a,h,g=T.state();e=10;prior=json.loads((T.HERE/'R6X2CertificateReceipt.json').read_bytes());assert prior['remaining']==[1,2,4,6,8,10,16,22] and e in prior['remaining'];r[T.P]=e;s=T.S+[T.P,e];del T.PATH[(10,2,2,2)]
 def walk(w,t,path):
  if path==(10,2,2,2):v=M.strong(w,t,h,6);assert v and v['closed'];return v
  v=T.cheap(w,t,h)
  if v:return v
  q=T.J10 if path==(10,) else T.PATH.get(path)
  if q is None:return T.leaf(w,t,h)
  d=T.exact_split(w,q,T.E.split(w,q));ls=[walk({**w,q:j},t+[q,j],path+(j,)) for j in d['spectrum']];return dict(scope=t,split=d,leaves=ls,closed=all(v['closed'] for v in ls))
 z=walk(r,s,(10,));assert z['closed'];return dict(scope=T.S,owner=T.P,previous=prior['remaining'],excluded=[10],remaining=[j for j in prior['remaining'] if j!=10],tree=z)
if __name__=='__main__':print(json.dumps(check(),sort_keys=True))
