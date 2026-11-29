"""H=5, exact 3^2: analytic proof certificate restricting Euler to a finite list."""
from pathlib import Path
import sys,itertools
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from ThreeTwo import *
# 6 slots: 3 high + Euler + up to 2 positive square. 13 and Euler are mandatory.

def run():
 out=[];witness={}
 for q in sorted({0}|{q for w,q in values if q%4==1}):
  if q and any((q+1)%d==0 for d in {5,7,11,19}):continue
  if q in {5,13}:continue
  Wq=v[q] if q else F(T+1,T); L=[(w,y) for w,y in values if y!=q or q==0]; slots=4
  # q+1 consumes some of the 3 units: each positive square pays another.
  if q:
   t=q+1
   while t%3==0:t//=3;slots-=1
   if slots<2:continue
  def pick(start,S,left,price):
   # less than left occupied positions also admitted; if upper>=2 with fewer and only generic left, mark survivor
   if price>=2:
    witness[q]=sorted(S);return True
   if left<=0:return False
   for j in range(start,len(L)):
    # Ordered all remaining factor products; before checking exact duplicate refund.
    if price*prod(w for w,y in L[j:j+left])<2:break
    w,y=L[j];new=price*w
    # Every pair of co-selected slots excludes negative square refunds (negative slots are high or Euler).
    for old in S:
     if old in parents[y]:new/=F(old*old+old+1,old*old)
     if y in parents[old]:new/=F(y*y+y+1,y*y)
    if pick(j+1,S|{y},left-1,new):return True
   return False
  price=base*v[13]*Wq
  if pick(0,{q,13},slots,price):out.append(q)
 print('H5 explicit surviving q',len(out),out[:45], 'generic?',0 in out);print('witness upper labels',witness);return out
if __name__=='__main__':run()
