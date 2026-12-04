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
         H/'H46Next/Verify.py', H/'H46Next/Cold.py', H/'H46Audit/Replay.py')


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
    proved=[12,46,58]
    assert frozen==residual['previous_open'] and residual['new_complete']==proved
    assert sorted(set(frozen)-set(proved))==residual['open'] and not residual['key_closed'] and not residual['shard_closed']
    w={k:r['windows'] for k,r in json.loads((H/'Transfer.json').read_bytes()).items()}
    w['22']={str(i):[1] for i in range(11,22)}  # asserted by both h=22 checkers
    del w['46'] # Both complete-support h46 forest replays above cover these windows.
    assert residual['high_euler_exponent']==1 and set(w)==set(residual['high_i_inclusive'])
    for h,(lo,hi) in residual['high_i_inclusive'].items():assert w[h]=={str(i):[1] for i in range(lo,hi+1)}
    print('VERIFIED first-axis subtraction:',frozen,'minus',proved,'=',residual['open'])

if __name__=='__main__':main()
