"""Unified offline replay of this research overlay. Default: all declared groups.
Use --list, or choose named groups. Historical hash replay needs git object e9e164c2.
Compiled optional roughness certificates have a separate build/replay group.
"""
from pathlib import Path
import sys,subprocess,argparse,time
H=Path(__file__).resolve().parent; ROOT=H.parents[1]
GROUPS={
 'ledger':['Index.py','Matrix/Build.py','Matrix/Delta.py','Matrix/Current.py','IntegrationAudit.py'],
 'full19':['F/Full19.py'],
 'full276':['F/Full276Gate.py','Hybrid/TreeReplay.py --full'],
 'even':['RunPivots.py','F/BatchAudit.py','F/PriceAudit.py','F/EmissionAudit.py'],
 'odd':['Matrix/EulerOdd/Check.py','Matrix/EulerOdd/Audit.py','Matrix/EulerOdd/NetDelta.py','Matrix/EulerOdd/More.py','Matrix/EulerOdd/Audit.py --more','Matrix/EulerOdd/Surplus.py','Matrix/EulerOdd/SurplusAudit.py','Matrix/EulerOdd/Child105.py'],
 'forest':['B/All.py'],
 'hybrid':['Hybrid/StateReplay.py','F/Nested276.py','Hybrid/Check31.py','F/Nested31.py'],
 'dual432':['Dual432.py'],
 'sources':['EmitterOrder.py','E/CheckFrontier.py','E/VerifyPairs.py','E/HighOrder.py --low 151','E/OrderCylinders.py --cut 151','E/AllExponents.py'],
 'depths':['E/Deep3/Replay.py'],
 'anonymous':['C/Check.py','C/Chain1163.py','C/Shared/Verify.py'],
 'abundance':['D/All.py','F/ThreeHighAudit.py','F/FourHighAudit.py','F/FiveHighAudit.py'],
 'lattice':['Lattice/Check.py','Lattice/SmallKeys/Check.py'],
 'targets':['A/VerifyAll.py'],
 'twopivots':['TwoPivots/VerifyAll.py','RemainingSix.py'],
 'negative':['Tamper.py'],
}
def run(path,*args):
    start=time.monotonic();path=(H/path).resolve();print('BEGIN',path.relative_to(ROOT),*args,flush=True)
    subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],check=True,cwd=ROOT)
    print('END',path.name,'%.2fs'%(time.monotonic()-start),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification under -O is not permitted')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--list',action='store_true');ap.add_argument('groups',nargs='*');args=ap.parse_args()
    if args.list:print('\n'.join('%s: %s'%(k,'; '.join(v)) for k,v in GROUPS.items()));sys.exit(0)
    groups=args.groups or list(GROUPS);bad=set(groups)-set(GROUPS)
    if bad:ap.error('unknown groups: '+str(sorted(bad)))
    for k in groups:
        for line in GROUPS[k]:run(*line.split())
    print('PASS selected groups:',','.join(groups),'(research scope only; not a proof of N>10^2400)')
