"""Under H=5 and 3^2, prove q!=5 impossible by certifying all high/Euler exceptions are named (or bound the surviving anonymous buckets)."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from ThreeTwo import *
from Stripped import possible

def run():
 res={};
 from ThreeFive import run as premask
 qs=premask();assert qs==[61,73,157,193,277,313,337,397,421,5113,17293,28057,147073]
 for q in qs:
  U=[(w,y) for w,y in values if y!=q]; maxslots=4;allsets=[]
  def pick(start,S,left,price):
   if price>=2:allsets.append(tuple(sorted(S)));return
   if not left:return
   for j in range(start,len(U)):
    if price*prod(w for w,y in U[j:j+left])<2:break
    w,y=U[j];p=price*w
    for old in S:
     if old in parents[y]:p/=F(old*old+old+1,old*old)
     if y in parents[old]:p/=F(y*y+y+1,y*y)
    pick(j+1,S|{y},left-1,p)
  pick(0,{13,q},4,base*v[13]*v[q]);res[q]=allsets
  print(q,len(allsets),min(len(s) for s in allsets),any(0 in s for s in allsets))
  assert all(len(s)==6 and 0 not in s for s in allsets)
 V=set(x for a in res.values() for s in a for x in s)
 assert all(possible(p,0)==1 for p in V) and all(possible(q,1)==1 for q in res)
 print('excluding',len(V),'positions;',sum(map(len,res.values())),'six-tuples; H=5,3^2 => Euler=5^1')
if __name__=='__main__':run()
