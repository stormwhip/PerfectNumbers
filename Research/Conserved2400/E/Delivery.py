"""E deliverable verification: bundle integrity plus primary complete firsts, additional exact axes, singleton and its tail. No CAS/network/third-party packages. Per-mode entrypoints in Manifest."""
import sys,subprocess
from pathlib import Path
H=Path(__file__).resolve().parent
if __name__=='__main__':
 assert __debug__;cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0'];jobs=[('FreezeRows.py',[]),('ThinFull.py',[]),('Whole46.py',[]),('Shortlist.py',[]),('CertifiedRest.py',[]),('AugCheck.py',[]),('FinalSingle.py',['--full']),('Remainder.py',[])]
 if '--historical' in sys.argv:jobs.append(('Whole24.py',['--all']))
 for py,args in jobs:
  print('START',py,*args,flush=True);subprocess.run(cmd+[str(H/py)]+args,check=True)
 print('PASS E package; f4,6,24 complete; not the whole key',flush=True)
