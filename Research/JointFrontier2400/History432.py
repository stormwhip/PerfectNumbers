"""Rebuild the original 26-fiber cover, then optionally cold-run its archived proofs.
Each subprocess below is a pure check, not generation or network discovery.
"""
import subprocess,sys,json
from pathlib import Path
from math import gcd
HERE=Path(__file__).resolve().parent;R=HERE.parent;N=R/'Night2400';U=R/'UnifiedEvening2400';F=R/'FinalNight2400';t=11842464881317660217;p=19;B=10**2400

def domain():
 A=(p**433-1)//18;assert A%t==0 and A%t**2;D=A//t;f=1;rows=[]
 while p**432*D*t**f<=B:
  if f%2==0 or f%4==1:
   X=p**432*t**f;S=A*((t**(f+1)-1)//(t-1));S//=S&-S;rest=S//gcd(S,X)
   if gcd(rest,X)==1 and X*rest<=B:rows.append(f)
  f+=1
 assert f==69
 groups=[[2,5,9,13,17,21,25,29,32,33,34],[4,8,10],[24,26,28,30],[18],[20,22],[1,12,14],[6,16]]
 assert sorted(sum(groups,[]))==rows
 spec=json.loads((U/'A/Accepted.json').read_bytes());assert spec['fixed']==[]
 print('PASS original 26 compatible first fibers; strict tail from 69; seven disjoint groups:',list(map(len,groups)),flush=True)

def cold():
 commands=[[N/'G2/Verify.py'],[N/'VerifyFibers.py',N/'Fibers19x432Three.json.gz'],[N/'FrontierTree.py',N/'Fibers19x432Price.json.gz'],[F/'Dual/Verify.py'],[F/'Dual/Explore.py'],[F/'Others/Audit18.py'],[U/'A/VerifyAll.py'],[U/'Dual432.py','6','16']]
 for cmd in commands:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*cmd],cwd=R.parent,check=True)
if __name__=='__main__':
 if not __debug__:raise SystemExit('require assertions')
 domain()
 if '--cold' in sys.argv:cold()
