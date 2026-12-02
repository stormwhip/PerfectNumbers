"""Parallel per-cell continuation of the last f30 obligation. Witnesses, not status, are transferable."""
from pathlib import Path
import sys,subprocess,json,argparse
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--seed',type=Path,required=True);p.add_argument('--hints',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--parent',type=int);p.add_argument('--workers',type=int,default=4);p.add_argument('--rounds',type=int,default=40);p.add_argument('values',nargs='+',type=int);a=p.parse_args()
def run(k):
    f=a.out/str(k);f.mkdir(exist_ok=True,parents=True);b=f/'best30.json';seed=b if b.exists() else a.seed
    with (f/'run.txt').open('w') as log:subprocess.run([sys.executable,'-B',str(H/'forest.py'),'30','--k','22','--extra',str(a.parent or k),*(['--deep',str(k)] if a.parent else []),'--online','--blocks','--head','96','--seed',str(seed),'--hints',str(a.hints),'--dir',str(f),'--rounds',str(a.rounds)],stdout=log,check=True)
    print(k,json.loads(b.read_bytes())['cert']['floor'],flush=True)
with ThreadPoolExecutor(a.workers) as pool:list(pool.map(run,a.values))
