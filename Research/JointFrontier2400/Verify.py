"""Independent selectable proof lanes. Default is the fast local ledger + 12 new leaves.

--cold adds original first-pivot certificates; --conditional adds current B/C/D/lead
arithmetic; --independent runs distinct V implementations. --zip FILE adds optional
external-data checks (original archive never imported or executed).
"""
from pathlib import Path
import argparse,subprocess,sys
HERE=Path(__file__).resolve().parent

def run(name,*args):
 p=HERE/name;print('RUN',name,*args,flush=True)
 # Audit programs import their own dedicated directory, not any ambient site package.
 code='import runpy,sys;from pathlib import Path;p=Path(sys.argv[1]).resolve();sys.path.insert(0,str(p.parent));sys.argv=sys.argv[1:];runpy.run_path(str(p),run_name="__main__")'
 subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0','-c',code,str(p),*args],cwd=p.parent,check=True)
if __name__=='__main__':
 if not __debug__:raise SystemExit('Do not use -O')
 parser=argparse.ArgumentParser(description=__doc__)
 for x in ['cold','conditional','independent']:parser.add_argument('--'+x,action='store_true')
 parser.add_argument('--zip',type=Path);a=parser.parse_args()
 run('Index.py');run('History432.py',*(['--cold'] if a.cold else []));run('Agents/A/Check.py');run('Projection.py')
 if a.conditional:
  for name,args in [('Seven21.py',[]),('Seven9.py',[]),('Agents/B/Weighted.py',[]),('Agents/B/Seal.py',[]),('Agents/C/Axis31.py',[]),('Agents/C/Check.py',[]),('Agents/D/GridProof.py',['--full'])]:run(name,*args)
 if a.independent:
  for n,args in [('Entry',[]),('VerifyFixed',[]),('Audit432',[]),('Audit7',[]),('Audit9',[]),('VerifyAxis',[]),('AuditE3',['1000000','758']),('Audit650',[]),('Audit650',['44,24'])]:run('Agents/V/'+n+'.py',*args)
 if a.zip:
  for n in ['Agents/D/AuditZhuLi.py','Agents/D/EqualitySupport.py','Agents/V/FinitePool.py']:run(n,str(a.zip.resolve()))
 print('PASS all requested lanes; omitted lanes were not run')
