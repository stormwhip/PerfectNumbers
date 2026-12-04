"""Read-only consolidated cold replay. Run from anywhere with Python 3.11+."""
import json
from pathlib import Path
import subprocess
import sys

H=Path(__file__).resolve().parent
R=H.parent
SCRIPTS=(R/'Dec04Frontier2400/LowKeys/Replay.py', H/'Windows.py', H/'CheckWindows.py',
         H/'Leaves/Export.py', H/'Leaves/ReplayLeaves.py', H/'Leaves/TestLeaves.py',
         H/'CRT/Verify.py', H/'Lattice/Replay.py',H/'Forest/Replay.py',H/'Forest/Negative.py',
         H/'CheckForest.py', H/'Transfer.py', H/'CheckTransfer.py', H/'Low/Check.py',
         H/'H22/Replay.py', H/'Check22.py', H/'Joint/Replay.py', H/'Joint/Cold38.py', H/'H12Next/Check.py',
         H/'H46Next/Verify.py', H/'H46Next/Cold.py', H/'H46Audit/Replay.py',
         H/'H2Next/Whole.py', H/'H4Next/CheckDeep.py', H/'H6Next/CheckH6.py',
         H/'H6Next/TestH6.py', H/'HighNext/Verify40.py', H/'HighNext/Negative40.py', H/'H22Audit/Union.py', H/'H36Next/Verify.py', H/'H42Next/Verify.py', H/'H42Next/Cold.py')


def run(path,*args):
    print('===',path.relative_to(R.parent),flush=True)
    subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],check=True)


def main():
    if not __debug__:raise RuntimeError('Run without -O')
    for path in SCRIPTS:run(path,*(['--check'] if path.name=='Export.py' else []))
    residual=json.loads((H/'Frontier.json').read_bytes())
    frozen=json.loads((R/'FlashOvernight2400/Keys7low/718/Residual718.json').read_bytes())['open']
    ledger=json.loads((R.parent/'StudyDec02/Key11x6/OpenFrontier.json').read_bytes())
    assert ledger['KeyToShards']['7,18']==[residual['shard']] and ledger['ShardRemainders'][residual['shard']]==[residual['key']]
    proved=[2,4,6,12,22,36,40,42,46,58]
    assert frozen==residual['previous_open'] and residual['new_complete']==proved
    assert sorted(set(frozen)-set(proved))==residual['open'] and not residual['key_closed'] and not residual['shard_closed']
    w={k:r['windows'] for k,r in json.loads((H/'Transfer.json').read_bytes()).items()}
    w['22']={str(i):[1] for i in range(11,22)}  # asserted by both h=22 checkers
    for h in proved:w.pop(str(h),None)
    import runpy
    high=runpy.run_path(str(H/'HighNext/Verify.py'))['verify']()
    for h,rows in high.items():
        if str(h) in w:w[str(h)]={k:a for k,a in w[str(h)].items() if not rows[int(k)][0]}
    assert residual['high_euler_exponent']==1 and set(w)==set(residual['high_i_inclusive'])
    for h,(lo,hi) in residual['high_i_inclusive'].items():assert w[h]=={str(i):[1] for i in range(lo,hi+1)}
    print('VERIFIED first-axis subtraction:',frozen,'minus',proved,'=',residual['open'])

if __name__=='__main__':main()
