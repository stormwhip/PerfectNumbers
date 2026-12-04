"""Full leave-no-open-fiber replay. Python 3.11+, stock stdlib, no network or writes.
Optional --jobs 4 runs independent read-only arithmetic jobs concurrently.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic

H=Path(__file__).resolve().parent
R=H.parent
SCRIPTS=(R/'Dec04Frontier2400/LowKeys/Replay.py', H/'Windows.py', H/'CheckWindows.py',
         H/'Leaves/Export.py', H/'Leaves/ReplayLeaves.py', H/'Leaves/TestLeaves.py',
         H/'CRT/Verify.py', H/'Lattice/Replay.py', H/'Forest/Replay.py', H/'Forest/Negative.py',
         H/'CheckForest.py', H/'Transfer.py', H/'CheckTransfer.py', H/'Low/Check.py',
         H/'H22/Replay.py', H/'Check22.py', H/'Joint/Replay.py', H/'Joint/Cold38.py', H/'H12Next/Check.py',
         H/'H46Next/Verify.py', H/'H46Next/Cold.py', H/'H46Audit/Replay.py',
         H/'H2Next/Whole.py', H/'H4Next/CheckDeep.py', H/'H6Next/CheckH6.py', H/'H6Next/TestH6.py',
         H/'HighNext/Verify40.py', H/'HighNext/Negative40.py', H/'H22Audit/Union.py', H/'H36Next/Verify.py',
         H/'H42Next/Verify.py', H/'H42Next/Cold.py', H/'H28Next/Replay.py', H/'H28Audit/Check.py',
         H/'H28Audit/Tests.py', H/'H30Next/Small.py', H/'H30Mixed/Verify.py', H/'H30Parity/Verify.py',
         H/'H718Audit/Check.py', H/'H718Audit/Tests.py')


def run(path):
    args=['--check'] if path.name=='Export.py' else ['--history'] if path==H/'H718Audit/Check.py' else []
    command=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args]
    # Every subprocess must exit successfully. Keep all errors visible.
    p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    report=p.stdout.decode('utf-8',errors='replace')
    print(f"=== {path.relative_to(R.parent)} | exit {p.returncode}\n{report}",flush=True)
    p.check_returncode()


def main():
    if not __debug__:raise RuntimeError('Run without -O')
    ap=argparse.ArgumentParser();ap.add_argument('--jobs',type=int,choices=range(1,9),default=1);args=ap.parse_args();t=monotonic()
    with ThreadPoolExecutor(args.jobs) as pool:list(pool.map(run,SCRIPTS))
    # HighNext proves the i=18,19 prefix of h30. The later checkers assume
    # i>=20 (or 23 on the 3-present branch); verify the seam explicitly.
    import runpy
    high=runpy.run_path(str(H/'HighNext/Verify.py'))['verify']()
    w=json.loads((H/'Windows.json').read_bytes())['30']['windows']
    assert set(w)=={str(i) for i in range(18,30)} and all(v==[1] for v in w.values())
    assert all(high[30][i][0] for i in (18,19))
    caps=json.loads((H/'H30Mixed/Final.json').read_bytes());assert set(caps)=={'0','3','5'} and all(c['closed'] for c in caps.values())
    assert {b:c['minimum_i'] for b,c in caps.items()}=={'0':20,'3':23,'5':20}  # 3,20..22 directly covered by Small
    residual=json.loads((H/'Frontier.json').read_bytes())
    frozen=json.loads((R/'FlashOvernight2400/Keys7low/718/Residual718.json').read_bytes())['open']
    ledger=json.loads((R.parent/'StudyDec02/Key11x6/OpenFrontier.json').read_bytes())
    assert ledger['KeyToShards']['7,18']==[residual['shard']] and ledger['ShardRemainders'][residual['shard']]==[residual['key']]
    proved=[2,4,6,12,22,28,30,36,40,42,46,58]
    assert frozen==residual['previous_open']==residual['new_complete']==proved
    assert residual['open']==[] and residual['key_closed'] and residual['shard_closed']
    print('VERIFIED: 44 = 30 historical forest + h8 + h66 + 12 complete fibers; key (7,18), singleton P7_I00007; open complement empty.',flush=True)
    print('Elapsed seconds:',round(monotonic()-t,2))

if __name__=='__main__':main()
