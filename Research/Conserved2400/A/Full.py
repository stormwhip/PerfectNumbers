"""Canonical 7:906 full relative theorem checker. No network, discovery modules, or repository writes.
Default: all new arithmetic and the frozen PR19 exponent computations. --historical adds inherited cold arithmetic.
Use --list or --part baseline|either|present|absent|historical; do not use -O. See Full.md for logical dependencies.
"""
from pathlib import Path
import argparse,subprocess,sys
P=Path(__file__).resolve().parent;R=P.parents[1];H=R/'FinalNight2400';D=P.parent/'Lead';F=P.parent/'F';J=R/'JointFrontier2400'

def file(path,*args):return [str(path),*map(str,args)]
def expr(path,code):return ['-c',f'import sys;sys.path.insert(0,{str(path)!r});'+code]
plan={
 'baseline':[file(J/'Seven21.py'),file(J/'Seven9.py')],
 'either':[file(P/'Check.py')],
 'present':[file(P/'CheckLinear.py','--small','115:3'),file(P/'ThreeDeep.py',220),file(P/'ThreeSquare.py',116,679,0,1,2)],
 'absent':[
  expr(D,'from Color import *;E=906;D=positive_loss(E,8,7)*loss(E)**30;assert all(7**(8*E+23*(E-s))*max(5,2*7**s-1)*D.denominator>B**8*D.numerator for s in range(241));print("PASS colour cutoff s>=241")'),
  file(P/'NoThree.py'), # also verifies all seventeen 160-digit ordinary trees and their bare price
  expr(D,'from Theta import stages;r=stages();assert set(r)==set(range(241,680)) and not any(any(isinstance(v,tuple) and v[0]=="cubic-not3" for v in vs) for vs in r.values());print("PASS q comes from Phi3")'),
  expr(D,'from InteriorPremium import base;assert base(5);print("PASS complementary interior half-power tax")'),
  expr(P,'from ColorForest import calc;assert calc(8,7,pattern="Color360")>10**360'),
  *[file(F/'FinalNorm.py',c,241,679,'--credit',360) for c in range(3)]],
 'historical':[
  *[file(H/'AuditNext'/n) for n in ['Gain906.py','FourFactors906.py','Seven906.py','Squarefree906.py','TwoPrimes906.py','Mid906.py','DeepMid906.py','SquareEmitter.py']],
  *[file(H/'Nineteen'/n) for n in ['Sparse906.py','SparseWindows.py']],
  *[file(H/'SparseSeven'/n) for n in ['VerifyPatterns.py','VerifyThreeFactors.py','AllSupport.py','PrimitiveSupport.py','SieveUpper.py']]]}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--historical',action='store_true');p.add_argument('--part',choices=plan);p.add_argument('--list',action='store_true');a=p.parse_args();order=[a.part] if a.part else ((['historical'] if a.historical else [])+['baseline','either','present','absent'])
 for k in order:
  for row in plan[k]:
   if row[0]!='-c':assert Path(row[0]).is_file(),row
   print(k,*row,flush=True)
   if not a.list:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*row],check=True)
 if not a.list:print('PASS',('canonical 7:906 (frozen mathematical dependencies in Full.md)' if not a.part else f'component {a.part}'),flush=True)
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 main()
