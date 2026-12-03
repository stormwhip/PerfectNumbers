"""Cold verification of the paired local certificates over the accepted 537 baseline."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter
HERE=Path(__file__).resolve().parent
CHAIN=(100,120,135,140)
PREDECESSOR={120:100,135:120,140:135}
INTERNAL_K=140
BANDS=(1100000,2500000,5500000)
ANCHORS=(('A',0,29),('C',0,27),('C',62,0),('C',0,26))

def check(xs):
    print('RUN',*map(str,xs),flush=True);subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*map(str,xs)],check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workers',type=int,default=2);p.add_argument('--cpp-prefilter',type=Path);p.add_argument('--part',choices=('all','net','positions','bands','sets'),default='all');a=p.parse_args()
    if not __debug__ or a.workers<1:raise ValueError('assertions and positive worker count required')
    # Explicit inventory: removing a file or adding undisclosed/inconsistent bands
    # is not an empty-window proof. Parts are for independent replay, not permission
    # to transfer an unverified arithmetic dependency.
    expected_files={f'{k}-{i:03d}-{j:03d}.json.gz' for k,i,j in ANCHORS}
    if {f.name for f in (HERE/'Positions').glob('*.json.gz')}!=expected_files:raise ValueError('wrong position packet inventory')
    if {int(f.stem[4:]) for f in HERE.glob('Band*.json')}!=set(BANDS):raise ValueError('wrong band inventory')
    start=perf_counter()
    if a.part in ('all','positions'):
        for name in ('Test.py','Positions.py','Bounded.py','Sparse.py'):check([HERE/name])
    if a.part in ('all','net'):
        check([HERE/'Rebates.py'])
        check([HERE/'NetGrid.py','--K',CHAIN[0],'--prove','--workers',a.workers,'--compare',HERE/'Net100.json'])
        for index,new in enumerate(CHAIN[1:],1):
            old=PREDECESSOR[new]
            if old not in CHAIN[:index] or old>=new:raise ValueError('unproved predecessor')
            check([HERE/'NetBudget.py',new,'--prior',old]);check([HERE/'NetGrid.py','--K',new])
        if INTERNAL_K>CHAIN[-1]:check([HERE/'NetBudget.py',INTERNAL_K,'--internal'])
    if a.part in ('all','bands'):
        lo=1000000
        for hi in BANDS:
            flags=['--cpp-prefilter',a.cpp_prefilter.resolve(strict=True)] if a.cpp_prefilter else []
            check([HERE/'Band.py','--after',lo,'--through',hi,'--workers',a.workers,*flags]);lo=hi
    if a.part in ('all','sets'):
        check([HERE/'Coverage.py','--compare',HERE/'Residual.json'])
    print('PASS paired',a.part,round(perf_counter()-start,3),'s',flush=True)

if __name__=='__main__':main()
