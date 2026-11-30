"""Final cold reconstruction of 7:34 first rows 4 and 6 relative to the historical 72/78-first and 71/321-child proof. Each distinct checker stage is isolated: labels promoted later may weaken an earlier raw bound."""
from pathlib import Path
import subprocess,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Reroot import *
from Quick import known
Z=28526906523160405601; BIG=1124197686894104923906367147119885657235343427420831471

def stage(s):
 import GrowCheck as G
 if s=='baseline':
  import Shortlist as L
  base=json.loads((H/'Axis.json').read_bytes());more=json.loads((H/'Additional.json').read_bytes());L.check_axis({f:base[f]|more[f] for f in ('4','6')});return
 if s=='static':
  configure();oldq=A.Q[4];p=A.child_domain([(7,34),(A.T,4)],(19,),oldq)[0];a=A.calc(4,6,p['6']);assert a is not None;print('Q6',a,flush=True)
  for h,z,skip in [(4,BIG,set()),(1,Z,{2,4,6,10,12,18})]:
   assert A.check(z);children,t=A.child_domain(p[str(h)],(19,),z);assert (len(children),t)==((6,40) if h==4 else (25,116));passed=[]
   for j,pk in children.items():
    if int(j) not in skip:
     w=A.calc(4,int(j),pk);assert w is not None;passed.append(int(j));print('STATIC',h,j,w,flush=True)
   assert set(passed)|skip==set(map(int,children)) and not set(passed)&skip
  return
 if s=='grow':
  configure('NextBank.json','NextChains.json');
  for k in [2,4,6,8,10,12]:G.verify(6,k)
  for k in [10,16]:G.verify(4,k)
  for k in [2,4,10,12,18]:G.verify(4,1,(Z,k))
  return
 raise ValueError(s)
if __name__=='__main__':
 assert __debug__
 if len(sys.argv)>1:stage(sys.argv[1])
 else:
  for f,expected in [(4,{1,4,6,10,16}),(6,{2,4,6,8,10,12})]:
   d=A.child_domain([(7,34),(A.T,f)],(19,),A.Q[f])[0];base=json.loads((H/'Axis.json').read_bytes());sup=json.loads((H/'Additional.json').read_bytes());assert set(map(int,d))-set(known[f])-set(map(int,base[str(f)]))-set(map(int,sup[str(f)]))==expected
  exe=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0'];
  for s in ('baseline','static','grow'):subprocess.run(exe+[str(H/'Whole46.py'),s],check=True)
  subprocess.run(exe+[str(H/'ZLast.py')],check=True);print('PASS complete firsts f=4,6; relative to archived exact child domain; alongside f24 = 75/78',flush=True)
