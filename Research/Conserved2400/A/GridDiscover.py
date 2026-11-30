"""Discovery only multi-start exact dual weight ascent on externally fixed child. Outputs small proof witness on success."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from GridChild import *

def opt(mask,extra=()):
 k=8;mode='spec18';head=96;m=D.Model('2,2',mode,mask,((Z,10),*extra),head=head);w=warm();ledger=json.loads((H.parent/'Lead'/'GridDualLedger.json').read_text());starts=[{int(p):a for p,a in ledger['10'][str(mask)][1].items()},w,{},*[{int(p):a for p,a in vv[1].items()} for vv in ledger['2'].values()]];best=0;bestw={}
 def accept(v,W):
  nonlocal best,bestw
  if v>best:best=v;bestw=W.copy();print(mask,extra,(len(str(v))-1)//8,len(W),flush=True)
  if v>B**k:
   (H/f'GridZ10-{mask}.json').write_text(json.dumps({'weight':W,'extra':extra,'head':head,'mode':mode}));return True
  return False
 for st in starts:
  W={p:a for p,a in st.items() if p in m.labels};v,_=m.solve(W,k); 
  if accept(v,W):return True
 for it in range(180):
  W=bestw.copy();v,grad=m.solve(W,k,True);rank=sorted(grad,key=lambda p:abs(grad[p])*p.bit_length(),reverse=True);attempts=[]
  for amt in [1,2,4,7]:
   for take in [1,3,10,30,100,1000]:
    ww=W.copy()
    for p in rank[:take]:
     x=max(0,min(k-1,ww.get(p,0)+(amt if grad[p]>0 else -amt)))
     if x:ww[p]=x
     elif p in ww:del ww[p]
    if ww!=W and ww not in attempts:attempts.append(ww)
  for ww in attempts:
   z,_=m.solve(ww,k)
   if accept(z,ww):return True
  if best==v:break
 return False
if __name__=='__main__':opt(int(sys.argv[1]))
